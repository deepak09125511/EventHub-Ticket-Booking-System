from rest_framework import serializers
from .models import Event


class EventSerializer(serializers.ModelSerializer):

    class Meta:
        model = Event
        fields = '__all__'

from .models import Event, Booking

class BookingSerializer(serializers.ModelSerializer):

    class Meta:
        model = Booking
        fields = [
            'id',
            'user',
            'event',
            'ticket_count',
            'total_price',
            'booking_date',
            'status'
        ]

        read_only_fields = [
            'id',
            'user',
            'event',
            'total_price',
            'booking_date',
            'status'
        ]
        
class AddSeatsSerializer(serializers.Serializer):
    seats = serializers.IntegerField(min_value=1)