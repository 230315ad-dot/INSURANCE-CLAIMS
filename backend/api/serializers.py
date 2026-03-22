from rest_framework import serializers
from .models import ClaimRecord


class ClaimRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClaimRecord
        fields = '__all__'


class PredictInputSerializer(serializers.Serializer):
    pre_existing        = serializers.BooleanField()
    waiting_period_done = serializers.BooleanField()
    icu_multiplier      = serializers.FloatField(min_value=1.0, max_value=5.0)
    surgery_covered     = serializers.BooleanField()
    excluded            = serializers.BooleanField()
    claim_amount        = serializers.FloatField(min_value=0)
    policy_type         = serializers.ChoiceField(choices=['basic','standard','premium'])
    network_hospital    = serializers.BooleanField()
    previous_claims     = serializers.IntegerField(min_value=0)
    gender              = serializers.CharField(required=False, allow_blank=True)
    age_group           = serializers.CharField(required=False, allow_blank=True)


class TextInputSerializer(serializers.Serializer):
    text = serializers.CharField(min_length=5)
