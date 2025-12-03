from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from .forms import SignUpForm, PassengerForm
from .models import Train, TrainClass, Seat, Booking, Payment
from decimal import Decimal
from django.http import HttpResponse
import qrcode
from io import BytesIO
from django.core.files.base import ContentFile
from django.conf import settings
import os


# ---------------- HOME PAGE ----------------
def index(request):
    trains = Train.objects.all()[:6]
    return render(request, 'booking/index.html', {'trains': trains})


# ---------------- SIGNUP ----------------
def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('booking:index')
    else:
        form = SignUpForm()
    return render(request, 'booking/signup.html', {'form': form})


# ---------------- LOGIN ----------------
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('booking:index')
    else:
        form = AuthenticationForm()
    return render(request, 'booking/login.html', {'form': form})


# ---------------- LOGOUT ----------------
def logout_view(request):
    logout(request)
    return redirect('booking:index')


# ---------------- SEARCH TRAINS ----------------
def search_trains(request):
    q_from = request.GET.get('from')
    q_to = request.GET.get('to')
    date = request.GET.get('date')

    trains = Train.objects.all()

    if q_from:
        trains = trains.filter(source__icontains=q_from)
    if q_to:
        trains = trains.filter(destination__icontains=q_to)

    return render(request, 'booking/search_results.html', {
        'trains': trains,
        'from': q_from,
        'to': q_to,
        'date': date
    })


# ---------------- TRAIN DETAIL ----------------
def train_detail(request, train_id):
    train = get_object_or_404(Train, pk=train_id)
    classes = train.classes.all()
    return render(request, 'booking/train_detail.html', {
        'train': train,
        'classes': classes
    })


# ---------------- SEAT SELECTION ----------------
@login_required
def seat_selection(request, train_class_id):
    train_class = get_object_or_404(TrainClass, pk=train_class_id)
    seats = train_class.seats.all().order_by('seat_no')

    if request.method == 'POST':
        selected = request.POST.getlist('seat')
        if not selected:
            return render(request, 'booking/seat_selection.html', {
                'train_class': train_class,
                'seats': seats,
                'error': 'Please select at least one seat.'
            })

        request.session['selected_seats'] = selected
        request.session['train_class_id'] = train_class_id

        return redirect('booking:passenger_details', train_class_id=train_class_id)

    return render(request, 'booking/seat_selection.html', {
        'train_class': train_class,
        'seats': seats
    })


# ---------------- PASSENGER DETAILS ----------------
@login_required
def passenger_details(request, train_class_id):
    train_class = get_object_or_404(TrainClass, pk=train_class_id)
    selected = request.session.get('selected_seats', [])

    if not selected:
        return redirect('booking:seat_selection', train_class_id=train_class_id)

    if request.method == 'POST':
        form = PassengerForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data

            quota = data['quota']
            discount = 0

            if quota == "STUDENT":
                discount = 20
            elif quota == "SENIOR":
                discount = 50

            seat_count = len(selected)
            total_price = (train_class.price * Decimal(seat_count))
            total_price = total_price - (total_price * Decimal(discount) / 100)

            booking = Booking.objects.create(
                user=request.user,
                train=train_class.train,
                train_class=train_class,
                passenger_name=data['passenger_name'],
                passenger_age=data['passenger_age'],
                passenger_gender=data['passenger_gender'],
                quota=quota,
                discount_pct=discount,
                total_price=total_price
            )

            # Assign seats
            for s in selected:
                seat_obj = train_class.seats.get(seat_no=s)
                seat_obj.is_booked = False  # stays unbooked until payment
                booking.seats.add(seat_obj)

            booking.save()

            # Create payment record
            Payment.objects.create(booking=booking, amount=total_price)

            return redirect('booking:payment', booking_id=booking.id)

    else:
        form = PassengerForm()

    return render(request, 'booking/passenger_details.html', {
        'form': form,
        'train_class': train_class,
        'selected': selected
    })


# ---------------- PAYMENT PAGE ----------------
@login_required
def payment_page(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)

    if request.method == 'POST':
        payment = booking.payment
        payment.paid = True
        payment.transaction_id = f"TXN{booking.id}"
        payment.save()

        # Mark seats as booked
        for seat in booking.seats.all():
            seat.is_booked = True
            seat.save()

        return redirect('booking:payment_success', booking_id=booking.id)

    return render(request, 'booking/payment.html', {'booking': booking})


# ---------------- PAYMENT SUCCESS ----------------
@login_required
def payment_success(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    return render(request, 'booking/payment_success.html', {'booking': booking})


# ---------------- TICKET WITH QR CODE ----------------
@login_required
def ticket_view(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id)

    qr_data = f"BookingID: {booking.booking_id} | Passenger: {booking.passenger_name}"
    qr = qrcode.make(qr_data)

    buffer = BytesIO()
    qr.save(buffer, format='PNG')
    img_str = buffer.getvalue()

    import base64
    qr_b64 = base64.b64encode(img_str).decode('ascii')

    return render(request, 'booking/ticket.html', {
        'booking': booking,
        'qr_b64': qr_b64
    })

    