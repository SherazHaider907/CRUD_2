from django.shortcuts import render, HttpResponseRedirect,redirect
from .forms import UserForm
from .models import User
from django.db import transaction
from django.views.generic.base import TemplateView, RedirectView
from django.views import View

# Create your views here.
# Base-Class-Based CRUD Application Using Django
class UserAddShowView(TemplateView):
    template_name = 'enroll/add_and_show.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        fm = UserForm()
        UserFrom =User.objects.all() # fetch all records from User table and send to template
        context ={'form': fm, 'user': UserFrom}
        return context
    def post(self, request):
        if request.method == 'POST':
        # Handle form submission logic here
            fm = UserForm(request.POST)
            if fm.is_valid():
                nm = fm.cleaned_data['name']
                em = fm.cleaned_data['email']
                pw =  fm.cleaned_data['password']
                reg = User(name=nm, email=em, password=pw)
                reg.save()
                return HttpResponseRedirect('/') 


# This is class  update/Edit data
class UserUpdateView(View):
    template_name = 'enroll/update.html'

    def get(self, request, id):
        user = User.objects.get(pk=id)
        form = UserForm(instance=user)
        return render(request, self.template_name, {'form': form})

    def post(self, request, id):
        user = User.objects.get(pk=id)
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('/')
        return render(request, self.template_name, {'form': form}) 

# This Class delete data

class UserDeleteView(RedirectView):
    url = ('/')   # redirect after delete
    permanent = False

    def post(self, request, *args, **kwargs):
        id = kwargs.get('id')

        with transaction.atomic():
            # Delete the requested user
            User.objects.get(pk=id).delete()

            # Get all users with id greater than the deleted id
            users_to_update = User.objects.filter(id__gt=id).order_by('id')

            # Update their IDs to fill the gap
            for index, user in enumerate(users_to_update, start=id):
                User.objects.filter(id=user.id).update(id=index)

        return super().post(request, *args, **kwargs)
    