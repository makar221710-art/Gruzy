from django.db import models


class Machine(models.Model):
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    description = models.TextField()
    capacity = models.CharField(max_length=120)
    price = models.PositiveIntegerField()
    icon = models.CharField(max_length=10)
    busy = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class Order(models.Model):
    machine = models.ForeignKey(Machine, related_name="orders", on_delete=models.PROTECT)
    customer_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=100)
    address = models.TextField()
    work_date = models.CharField(max_length=20)
    work_time = models.CharField(max_length=20)
    shift_hours = models.CharField(max_length=20, default="Не указано")
    comment = models.TextField(default="Нет комментария")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"Заказ #{self.pk} — {self.machine.name}"