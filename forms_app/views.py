from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.shortcuts import render, redirect
from .forms import ProfileForm, CustomPasswordChangeForm

# Create your views here.

@login_required
def profile_view(request):
    """Страница профиля с редактированием логина, почты и сменой пароля"""
    
    user = request.user

    if request.method == "POST":
        profile_form = ProfileForm(request.POST, instance=user)
        password_form = CustomPasswordChangeForm(user, request.POST)

        if "save_profile" in request.POST and profile_form.is_valid():
            profile_form.save()
            return redirect("profile")

        if "change_password" in request.POST and password_form.is_valid():
            user = password_form.save()
            update_session_auth_hash(request, user)  # Чтобы не разлогинило после смены пароля
            return redirect("profile")

    else:
        profile_form = ProfileForm(instance=user)
        password_form = CustomPasswordChangeForm(user)

    return render(request, "profile.html", {"profile_form": profile_form, "password_form": password_form})