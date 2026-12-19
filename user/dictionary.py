from django.core.exceptions import ValidationError
from django.db.models import Count, Case, When, Value, IntegerField
from django.db.models.functions import Substr, Upper
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from db.models import Words
from shared.utils import CustomResponse





class DictionaryPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


def dictionary_words(grade):
    return Words.objects.filter(
        grade=grade,
        is_active=True,
        voice_status="GENERATED",
        is_valid=True,
    )


def short_meaning(text, limit=80):
    if not text:
        return None
    text = text.strip()
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


def split_words(text):
    """'brave, daring; bold' -> ['brave', 'daring', 'bold']"""
    if not text:
        return []
    parts = [p.strip() for p in text.replace(";", ",").split(",")]
    return [p for p in parts if p]


def get_dictionary_kid_grade(request, kid_id):
    """Same kid lookup as StartPractice."""
    if not kid_id:
        return None, CustomResponse.errorResponse(description="Kid ID is required")

    try:
        kid = (
            request.user.kids
            .filter(id=kid_id, is_active=True)
            .select_related("grade")
            .first()
        )
    except (ValueError, ValidationError):
        kid = None

    if not kid:
        return None, CustomResponse.errorResponse(description="Invalid kid")

    if not kid.grade_id:
        return None, CustomResponse.errorResponse(description="Grade not set for this kid")

    return kid.grade, None


class DictionaryWordListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        grade, error = get_dictionary_kid_grade(request, request.GET.get("kid_id"))
        if error:
            return error

        search = (request.GET.get("search") or "").strip()
        letter = (request.GET.get("letter") or "").strip().upper()

        if letter and (len(letter) != 1 or not letter.isalpha()):
            return CustomResponse.errorResponse(description="letter must be a single letter A-Z.")

        base = dictionary_words(grade)

        # ---------- A-Z with counts (grey out empty letters) ----------
        letter_counts = dict(
            base.annotate(first=Upper(Substr("word", 1, 1)))
            .values_list("first")
            .annotate(n=Count("id"))
        )
        letters = [
            {"letter": ch, "count": letter_counts.get(ch, 0)}
            for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        ]

        # ---------- filter ----------
        words = base
        mode = "ALL"

        if search:
            mode = "SEARCH"
            words = (
                words.filter(word__icontains=search)
                .annotate(
                    rank=Case(
                        When(word__iexact=search, then=Value(0)),
                        When(word__istartswith=search, then=Value(1)),
                        default=Value(2),
                        output_field=IntegerField(),
                    )
                )
                .order_by("rank", "word")
            )
        elif letter:
            mode = "LETTER"
            words = words.filter(word__istartswith=letter).order_by("word")
        else:
            words = words.order_by("word")

        words = words.only("id", "word", "part_of_speech", "meaning")

        paginator = DictionaryPagination()
        page = paginator.paginate_queryset(words, request) or []
        total = paginator.page.paginator.count if paginator.page else 0

        data = [
            {
                "id": str(w.id),
                "word": w.word,
                "first_letter": w.word[:1].upper(),
                "part_of_speech": w.part_of_speech,
                "short_meaning": short_meaning(w.meaning),
            }
            for w in page
        ]

        return CustomResponse.successResponse(
            data={
                "mode": mode,                     # ALL / LETTER / SEARCH
                "search": search or None,
                "letter": letter or None,
                "total_words": base.count(),      # "All words · 6 words"
                "letters": letters,
                "words": data,
                "page": paginator.page.number if paginator.page else 1,
                "has_next": paginator.page.has_next() if paginator.page else False,
            },
            total=total,                          # "3 matches" / "3 words"
            description="Words fetched successfully",
        )


class DictionaryWordDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, word_id):
        grade, error = get_dictionary_kid_grade(request, request.GET.get("kid_id"))
        if error:
            return error

        word = (
            dictionary_words(grade)
            .select_related("audio")
            .filter(id=word_id)
            .first()
        )
        if not word:
            return CustomResponse.errorResponse(description="Word not found", status=404)

        audio = getattr(word, "audio", None)

        syllables_text = word.syllabified_stressed_transcript or ""
        syllables = [
            s.strip()
            for s in syllables_text.replace("·", "-").replace(" ", "-").split("-")
            if s.strip()
        ]

        synonyms = split_words(word.synonym)
        antonyms = split_words(word.antonym)

        same_root = []
        if word.root_word:
            same_root = list(
                dictionary_words(grade)
                .filter(root_word__iexact=word.root_word)
                .exclude(id=word.id)
                .values_list("word", flat=True)[:5]
            )

        candidates = list(dict.fromkeys(synonyms + same_root))
        found = {}
        if candidates:
            for w in dictionary_words(grade).filter(word__in=candidates).exclude(id=word.id):
                found[w.word.lower()] = w

        related_words = [
            {"word": text, "id": str(found[text.lower()].id) if text.lower() in found else None}
            for text in candidates
        ]

        return CustomResponse.successResponse(
            data={
                "id": str(word.id),
                "word": word.word,
                "part_of_speech": word.part_of_speech,
                "ipa": word.phonetic_script,
                "sounds_like": word.syllabified_stressed_transcript,
                "syllables": syllables,
                "syllable_count": len(syllables),
                "origin": word.origin,
                "origin_word": word.origin_word,
                "origin_word_meaning": word.origin_word_meaning,
                "meaning": word.meaning,
                "example": word.usage,
                "synonyms": synonyms,
                "antonyms": antonyms,
                "related_words": related_words,
                "difficulty": word.difficulty,
                "audio": {
                    "pronunciation": audio.pronunciation_audio_url,
                    "meaning": audio.meaning_audio_url,
                    "usage": audio.usage_audio_url,
                } if audio else None,
            },
            description="Word details fetched successfully",
        )