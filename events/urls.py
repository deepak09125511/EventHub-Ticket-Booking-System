from django.urls import path
from .views import EventListCreateView
from .views import EventSearchView
from .views import EventUpdateView
from .views import EventDeleteView
from .views import BookingCreateView
from .views import AddSeatsView
from .views import MyBookingsView
from .views import CancelBookingView
urlpatterns = [
    path('', EventListCreateView.as_view(), name='events'),
    path('search/', EventSearchView.as_view(), name='event-search'),
    path('<int:pk>/', EventUpdateView.as_view(), name='event-update'),
    path('<int:pk>/delete/', EventDeleteView.as_view(), name='event-delete'),
    path('<int:pk>/book/', BookingCreateView.as_view(), name='book-event'),
    path('<int:pk>/add-seats/', AddSeatsView.as_view(), name='add-seats'),
    path('bookings/me/', MyBookingsView.as_view(), name='my-bookings'),
    path(
    'bookings/<int:pk>/cancel/',
    CancelBookingView.as_view(),
    name='cancel-booking'),
]