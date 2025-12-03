from django.contrib import admin
from .models import Train, TrainClass, Seat, Booking, Payment


admin.site.register(Train)
admin.site.register(TrainClass)
admin.site.register(Seat)
admin.site.register(Booking)
admin.site.register(Payment)
