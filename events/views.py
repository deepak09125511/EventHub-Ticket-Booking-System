from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework import status

from rest_framework.generics import DestroyAPIView
from rest_framework.generics import UpdateAPIView

from .models import Event
from .serializers import EventSerializer

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from .models import Booking
from .serializers import BookingSerializer
from .serializers import AddSeatsSerializer

class EventListCreateView(APIView):

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminUser()]

        return [IsAuthenticated()]

    def get(self, request):

        events = Event.objects.filter(
            date_time__gte=timezone.now()
        )

        serializer = EventSerializer(events, many=True)

        return Response(serializer.data)

    def post(self, request):

        serializer = EventSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
class EventSearchView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        events = Event.objects.filter(
            date_time__gte=timezone.now()
        )

        name = request.query_params.get('name')
        venue = request.query_params.get('venue')
        category = request.query_params.get('category')
        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        if name:
            events = events.filter(name__icontains=name)

        if venue:
            events = events.filter(venue__icontains=venue)

        if category:
            events = events.filter(category=category)

        if min_price:
            events = events.filter(ticket_price__gte=min_price)

        if max_price:
            events = events.filter(ticket_price__lte=max_price)

        if start_date:
            events = events.filter(date_time__date__gte=start_date)

        if end_date:
            events = events.filter(date_time__date__lte=end_date)

        serializer = EventSerializer(events, many=True)

        return Response(serializer.data)

class EventUpdateView(UpdateAPIView):

    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAdminUser]

class EventDeleteView(DestroyAPIView):
    queryset = Event.objects.all()
    permission_classes = [IsAdminUser]

class BookingCreateView(APIView):

    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, pk):

        event = get_object_or_404(
            Event.objects.select_for_update(),
            id=pk
        )

        ticket_count = request.data.get('ticket_count')

        if not isinstance(ticket_count, int) or isinstance(ticket_count, bool) or ticket_count < 1:
            raise ValidationError(
                "Ticket count must be an integer greater than zero."
            )

        if event.date_time <= timezone.now():
            raise ValidationError("Cannot book a past event.")

        if ticket_count > event.available_seats:
            raise ValidationError("Not enough seats available.")

        total_price = event.ticket_price * ticket_count

        booking = Booking.objects.create(
            user=request.user,
            event=event,
            ticket_count=ticket_count,
            total_price=total_price
        )

        event.available_seats -= ticket_count
        event.save(update_fields=['available_seats'])

        serializer = BookingSerializer(booking)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

class AddSeatsView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):

        serializer = AddSeatsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        event = get_object_or_404(
            Event.objects.select_for_update(),
            id=pk
        )

        additional_seats = serializer.validated_data['seats']

        event.available_seats += additional_seats
        event.save(update_fields=['available_seats'])

        return Response({
            "message": "Seats added successfully",
            "available_seats": event.available_seats
        })

class MyBookingsView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):

        bookings = Booking.objects.filter(
            user=request.user
        )

        serializer = BookingSerializer(
            bookings,
            many=True
        )

        return Response(serializer.data)

class CancelBookingView(APIView):
    permission_classes = [IsAuthenticated]
    @transaction.atomic
    def post(self, request, pk):

        booking = get_object_or_404(
            Booking.objects.select_for_update(),
            id=pk
        )

        # Check booking ownership
        if booking.user != request.user:
            return Response(
                {"error": "You cannot cancel someone else's booking."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Check whether already cancelled
        if booking.status == 'cancelled':
            return Response(
                {"error": "Booking is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check whether event has started
        event = Event.objects.select_for_update().get(
            id=booking.event_id
        )

        if event.date_time <= timezone.now():
            return Response(
                {"error": "Cannot cancel booking after the event has started."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Return seats
        event.available_seats += booking.ticket_count
        event.save(update_fields=['available_seats'])

        # Update booking status
        booking.status = 'cancelled'
        booking.save(update_fields=['status'])

        return Response({
            "message": "Booking cancelled successfully.",
            "available_seats": event.available_seats
        })