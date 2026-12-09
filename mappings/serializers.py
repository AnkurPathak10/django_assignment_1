from rest_framework import serializers

from doctors.serializers import DoctorSerializer
from patients.models import Patient
from .models import PatientDoctorMapping


class PatientDoctorMappingSerializer(serializers.ModelSerializer):
    doctor_details = DoctorSerializer(source='doctor', read_only=True)

    class Meta:
        model = PatientDoctorMapping
        fields = ['id', 'patient', 'doctor', 'doctor_details', 'created_at']
        read_only_fields = ['id', 'doctor_details', 'created_at']

    def get_fields(self):
        fields = super().get_fields()
        fields['patient'].queryset = Patient.objects.filter(created_by=self.context['request'].user)
        return fields
