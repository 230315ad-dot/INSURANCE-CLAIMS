from django.urls import path
from .views import PredictView, PredictTextView, BiasView, UploadView

urlpatterns = [
    path('predict/',      PredictView.as_view()),
    path('predict-text/', PredictTextView.as_view()),
    path('bias/',         BiasView.as_view()),
    path('upload/',       UploadView.as_view()),
]
