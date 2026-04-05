from datetime import date

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required

from .models import Machine, Order
from .forms import LoginForm, RegisterForm


def home(request):
    machines = Machine.objects.all()
    available_machines = machines.filter(busy=False)
    busy_machines = machines.filter(busy=True)

    context = {
        "machines": machines,
        "available_machines": available_machines,
        "busy_machines": busy_machines,
    }
    return render(request, "home.html", context)


@login_required
def order_machine(request, machine_id):
    machine = get_object_or_404(Machine, pk=machine_id)

    if machine.busy:
        messages.error(
            request,
            f'Техника "{machine.name}" сейчас занята и недоступна для заказа.'
        )
        return redirect("home")

    if request.method == "POST":
        customer_name = request.POST.get("customer_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        work_date = request.POST.get("work_date", "").strip()
        work_time = request.POST.get("work_time", "").strip()
        shift_hours = request.POST.get("shift_hours", "").strip()
        comment = request.POST.get("comment", "").strip()

        if not customer_name or not phone or not address or not work_date or not work_time:
            messages.error(request, "Пожалуйста, заполните все обязательные поля.")
            context = {
                "machine": machine,
                "today": date.today().isoformat(),
                "form_data": request.POST,
            }
            return render(request, "order_form.html", context)

        order = Order.objects.create(
            machine=machine,
            customer_name=customer_name,
            phone=phone,
            address=address,
            work_date=work_date,
            work_time=work_time,
            shift_hours=shift_hours or "Не указано",
            comment=comment or "Нет комментария",
        )

        machine.busy = True
        machine.save(update_fields=["busy"])

        request.session["last_order_id"] = order.id
        messages.success(request, "Заказ успешно оформлен.")

        return redirect("order_success")

    context = {
        "machine": machine,
        "today": date.today().isoformat(),
    }
    return render(request, "order_form.html", context)


@login_required
def order_success(request):
    order_id = request.session.get("last_order_id")
    if not order_id:
        return redirect("home")

    order = Order.objects.select_related("machine").filter(pk=order_id).first()
    if not order:
        return redirect("home")

    return render(request, "order_success.html", {"order": order, "machine": order.machine})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        messages.success(request, 'Вы успешно вошли в аккаунт.')
        next_url = request.GET.get('next') or request.POST.get('next')
        return redirect(next_url or 'home')

    return render(request, 'login.html', { 'form': form })


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Аккаунт успешно создан. Добро пожаловать!')
        return redirect('home')

    return render(request, 'register.html', { 'form': form })


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'Вы вышли из аккаунта.')
    return redirect('home')