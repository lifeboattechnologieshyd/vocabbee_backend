from django.urls import path

from db.models.compete import TournamentAnswers
from .compete import TournamentResultAPIView, TournamentLeaderboardAPIView, TournamentSubmitAnswerAPIView, \
    TournamentStartAPIView, TournamentJoinAPIView, TournamentListAPIView, TournamentHistoryAPIView, \
    TournamentAnswersAPIView
from .dailychallenges import DailyChallengesAPIView, DailyChallengeWordsAPIView, DailyChallengeSubmitAPIView, \
    DailyChallengeResultAPIView, DailyChallengeStatsAPIView, DailyChallengeHistoryAPIView
from .dictionary import DictionaryWordListAPIView, DictionaryWordDetailAPIView
from .practice import StartPractice, SubmitPracticeAnswer, SkipPracticeQuestion, EndPractice, PracticeStats, \
    PracticeHistoryAPIView, HomeStats
from .support import CreateSupportTicketAPIView, SupportTicketDetailAPIView, SendSupportMessageAPIView, \
    SubmitSupportTicketRatingAPIView
from .views import SendOtp, VerifyOTP, Profile, GradesList, AddKid, ApplyReferral, FileUploadView, SubjectListAPIView, \
    SendOtpV2, VerifyOTPV2

urlpatterns = [
    path("send-otp", SendOtp.as_view()),
    path("v2/send-otp", SendOtpV2.as_view()),
    path("verify-otp", VerifyOTP.as_view()),
    path("v2/verify-otp", VerifyOTPV2.as_view()),
    path("profile", Profile.as_view()),
    path("grades", GradesList.as_view()),
    path("kids", AddKid.as_view()),
    path("apply/referral", ApplyReferral.as_view()),

    path("practice/start", StartPractice.as_view()),
    path("practice/submit-answer", SubmitPracticeAnswer.as_view()),
    path("practice/skip-answer", SkipPracticeQuestion.as_view()),
    path("practice/end", EndPractice.as_view()),
    path("practice/attempts", PracticeHistoryAPIView.as_view()),
    path("practice/stats", PracticeStats.as_view()),


    path("subjects", SubjectListAPIView.as_view()),

    ####################################
    ## Daily Challenges
    ####################################
    path("daily-challenges", DailyChallengesAPIView.as_view()),
    path("daily-challenges/words", DailyChallengeWordsAPIView.as_view()),
    path("daily-challenges/submit", DailyChallengeSubmitAPIView.as_view()),
    path("daily-challenges/results", DailyChallengeResultAPIView.as_view()),
    path("daily-challenges/stats", DailyChallengeStatsAPIView.as_view()),
    path("daily-challenges/history", DailyChallengeHistoryAPIView.as_view()),


    path("home/stats", HomeStats.as_view()),
    path("file/upload",FileUploadView.as_view()),


    #############################################
    ## Support Urls
    #############################################

    path("support/tickets",CreateSupportTicketAPIView.as_view()),
    path("support/tickets/<uuid:ticket_id>/",SupportTicketDetailAPIView.as_view()),
    path("support/tickets/message", SendSupportMessageAPIView.as_view()),
    path("support/tickets/rate",SubmitSupportTicketRatingAPIView.as_view()),




    path("tournaments", TournamentListAPIView.as_view()),
    path("tournaments/join/<uuid:tournament_id>", TournamentJoinAPIView.as_view()),
    path("tournaments/start/<uuid:tournament_id>", TournamentStartAPIView.as_view()),
    path("tournaments/submit/<uuid:tournament_id>", TournamentSubmitAnswerAPIView.as_view()),
    path("tournaments/result/<uuid:tournament_id>", TournamentResultAPIView.as_view()),
    path("tournaments/leaderboard/<uuid:tournament_id>", TournamentLeaderboardAPIView.as_view()),
    path("tournaments/history", TournamentHistoryAPIView.as_view()),
    path("tournaments/answers", TournamentAnswersAPIView.as_view()),

    path("dictionary", DictionaryWordListAPIView.as_view()),
    path("dictionary/<uuid:word_id>", DictionaryWordDetailAPIView.as_view()),


]