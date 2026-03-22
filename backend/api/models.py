from django.db import models


class ClaimRecord(models.Model):
    POLICY_CHOICES   = [('basic','Basic'),('standard','Standard'),('premium','Premium')]
    DECISION_CHOICES = [('Approved','Approved'),('Rejected','Rejected'),('Review Required','Review Required')]

    # Input features
    pre_existing        = models.BooleanField(default=False)
    waiting_period_done = models.BooleanField(default=True)
    icu_multiplier      = models.FloatField(default=1.0)
    surgery_covered     = models.BooleanField(default=False)
    excluded            = models.BooleanField(default=False)
    claim_amount        = models.FloatField()
    policy_type         = models.CharField(max_length=20, choices=POLICY_CHOICES, default='standard')
    network_hospital    = models.BooleanField(default=True)
    previous_claims     = models.IntegerField(default=0)

    # Optional demographics (used for bias analysis)
    gender    = models.CharField(max_length=10, blank=True, null=True)
    age_group = models.CharField(max_length=20, blank=True, null=True)

    # Output
    decision    = models.CharField(max_length=20, choices=DECISION_CHOICES)
    probability = models.FloatField()

    # Metadata
    source     = models.CharField(max_length=20, default='form')  # form | text | upload
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Claim #{self.id} — {self.decision} ({self.probability:.2f})"
