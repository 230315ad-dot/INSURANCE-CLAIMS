"""API views — predict, predict-text, bias, upload."""
import pandas as pd
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import PredictInputSerializer, TextInputSerializer
from .models import ClaimRecord
from .predict import predict_single
from .shap_explainer import explain, generate_explanation, generate_human_explanation
from .nlp_extractor import extract_features
from .bias_analysis import compute_bias


def _save(features, result, source):
    ClaimRecord.objects.create(
        pre_existing        = features.get('pre_existing', False),
        waiting_period_done = features.get('waiting_period_done', True),
        icu_multiplier      = features.get('icu_multiplier', 1.0),
        surgery_covered     = features.get('surgery_covered', False),
        excluded            = features.get('excluded', False),
        claim_amount        = features.get('claim_amount', 0),
        policy_type         = features.get('policy_type', 'standard'),
        network_hospital    = features.get('network_hospital', True),
        previous_claims     = features.get('previous_claims', 0),
        gender              = features.get('gender', ''),
        age_group           = features.get('age_group', ''),
        decision            = result['decision'],
        probability         = result['probability'],
        source              = source,
    )


class PredictView(APIView):
    def post(self, request):
        s = PredictInputSerializer(data=request.data)
        if not s.is_valid():
            return Response({'error': 'Invalid input', 'details': s.errors}, status=400)
        try:
            f = s.validated_data
            result = predict_single(f)
            shap_values = explain(result['features_df'])
            _save(f, result, 'form')
            return Response({
                'decision':          result['decision'],
                'probability':       result['probability'],
                'shap':              shap_values,
                'explanation':       generate_explanation(shap_values),
                'human_explanation': generate_human_explanation(shap_values, result['decision']),
            })
        except Exception as e:
            return Response({'error': str(e)}, status=500)


class PredictTextView(APIView):
    def post(self, request):
        s = TextInputSerializer(data=request.data)
        if not s.is_valid():
            return Response({'error': 'Invalid input', 'details': s.errors}, status=400)
        try:
            features = extract_features(s.validated_data['text'])
            result   = predict_single(features)
            shap_values = explain(result['features_df'])
            _save(features, result, 'text')
            return Response({
                'decision':           result['decision'],
                'probability':        result['probability'],
                'extracted_features': features,
                'shap':               shap_values,
                'explanation':        generate_explanation(shap_values),
                'human_explanation':  generate_human_explanation(shap_values, result['decision']),
            })
        except Exception as e:
            return Response({'error': str(e)}, status=500)


class BiasView(APIView):
    def get(self, request):
        try:
            return Response(compute_bias())
        except Exception as e:
            return Response({'error': str(e)}, status=500)


class UploadView(APIView):
    REQUIRED = {'pre_existing','waiting_period_done','icu_multiplier','surgery_covered',
                'excluded','claim_amount','policy_type','network_hospital','previous_claims'}

    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({'error': 'No file provided.'}, status=400)

        name = file.name.lower()
        try:
            if name.endswith('.csv'):
                df = pd.read_csv(file)
            elif name.endswith(('.xlsx','.xls')):
                df = pd.read_excel(file, engine='openpyxl')
            else:
                return Response({'error': 'Only .csv and .xlsx files are supported.'}, status=400)
        except Exception as e:
            return Response({'error': f'File parse error: {e}'}, status=400)

        missing = self.REQUIRED - set(df.columns)
        if missing:
            return Response({'error': f'Missing columns: {sorted(missing)}'}, status=400)

        results, records = [], []
        for i, row in df.iterrows():
            try:
                f = {
                    'pre_existing': bool(row['pre_existing']), 'waiting_period_done': bool(row['waiting_period_done']),
                    'icu_multiplier': float(row['icu_multiplier']), 'surgery_covered': bool(row['surgery_covered']),
                    'excluded': bool(row['excluded']), 'claim_amount': float(row['claim_amount']),
                    'policy_type': str(row['policy_type']).lower(), 'network_hospital': bool(row['network_hospital']),
                    'previous_claims': int(row['previous_claims']),
                    'gender': str(row.get('gender','')), 'age_group': str(row.get('age_group','')),
                }
                r = predict_single(f)
                results.append({'row': i+1, 'decision': r['decision'], 'probability': r['probability']})
                records.append(ClaimRecord(
                    pre_existing=f['pre_existing'], waiting_period_done=f['waiting_period_done'],
                    icu_multiplier=f['icu_multiplier'], surgery_covered=f['surgery_covered'],
                    excluded=f['excluded'], claim_amount=f['claim_amount'], policy_type=f['policy_type'],
                    network_hospital=f['network_hospital'], previous_claims=f['previous_claims'],
                    gender=f['gender'], age_group=f['age_group'],
                    decision=r['decision'], probability=r['probability'], source='upload',
                ))
            except Exception as e:
                results.append({'row': i+1, 'error': str(e)})

        ClaimRecord.objects.bulk_create(records)
        return Response({'total_rows': len(df), 'processed': len(records), 'predictions': results})
