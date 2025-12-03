from django.db import models
from django.contrib.auth.models import User
import uuid


class Train(models.Model):
    name = models.CharField(max_length=200)
    number = models.CharField(max_length=20)
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    duration = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.number} - {self.name}"
    

CLASS_CHOICES = [
    ('GEN', 'General'),
    ('SL', 'Sleeper'),
    ('3A', 'AC 3 Tier'),
    ('2A', 'AC 2 Tier'),
    ('1A', 'AC First Class'),
]


class TrainClass(models.Model):
    train = models.ForeignKey(Train, on_delete=models.CASCADE, related_name='classes')
    class_code = models.CharField(max_length=3, choices=CLASS_CHOICES)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    total_seats = models.IntegerField()



def __str__(self):
    return f"{self.train} - {self.class_code}"


class Seat(models.Model):
    train_class = models.ForeignKey(TrainClass, related_name="seat_list", on_delete=models.CASCADE)
    seat_no = models.CharField(max_length=10)
    is_booked = models.BooleanField(default=False)


    def __str__(self):
        return f"{self.train_class} - {self.seat_no}"
    

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    train = models.ForeignKey(Train, on_delete=models.CASCADE)
    train_class = models.ForeignKey(TrainClass, on_delete=models.CASCADE)
    seats = models.ManyToManyField(Seat)
    booking_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    passenger_name = models.CharField(max_length=200)
    passenger_age = models.IntegerField()
    passenger_gender = models.CharField(max_length=20)
    quota = models.CharField(max_length=20, choices=[('NORMAL','Normal'),('STUDENT','Student'),('SENIOR','Senior')], default='NORMAL')
    discount_pct = models.IntegerField(default=0)
    total_price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.booking_id} - {self.user}"
    


class Payment(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    paid = models.BooleanField(default=False)
    amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    transaction_id = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"Payment {self.pk} - {self.booking if False else self.booking}" 