from django.db import IntegrityError
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.contrib.auth.models import User   

from .models import Employee
from .forms import EmployeeForm



def is_admin(user):
    return user.is_staff


@login_required
def employee_list(request):
    if request.user.is_staff:
        employees = Employee.objects.all()
    else:
        employees = Employee.objects.filter(user=request.user)

    total_employees = employees.count()
    total_departments = employees.values('department').distinct().count()

    return render(request, 'employees/employee_list.html', {
        'employees': employees,
        'total_employees': total_employees,
        'total_departments': total_departments,
        'current_page': 'dashboard', 
    })



@login_required
def employee_detail(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if not request.user.is_staff and employee.user != request.user:
        return HttpResponseForbidden()

    return render(request, 'employees/employee_detail.html', {
        'employee': employee,
        'current_page': 'profile', 
    })


@login_required
@user_passes_test(is_admin)
def employee_create(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)

        if form.is_valid():
            employee_id = form.cleaned_data['employee_id']

           
            if User.objects.filter(username=employee_id).exists():
                form.add_error(
                    'employee_id',
                    'An employee with this ID already exists.'
                )
            else:
                try:
                    # Create user
                    user = User.objects.create_user(
                        username=employee_id,
                        password='default123'
                    )

                    # Create employee
                    employee = form.save(commit=False)
                    employee.user = user
                    employee.save()

                    messages.success(
                        request,
                        f"Employee created successfully. "
                        f"Username: {employee_id}, Password: default123"
                    )
                    return redirect('employee_list')

                except IntegrityError:
                    form.add_error(
                        None,
                        'Something went wrong while creating the employee.'
                    )

    else:
        form = EmployeeForm()

    return render(request, 'employees/employee_form.html', {
        'form': form,
        'current_page': 'add_employee',
    })


@login_required
@user_passes_test(is_admin)
def employee_update(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, "Employee updated successfully.")
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)

    return render(request, 'employees/employee_form.html', {
        'form': form
    })


@login_required
@user_passes_test(is_admin)
def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if request.method == 'POST':
        user = employee.user  # get linked user
        employee.delete()
        user.delete()         # delete login account

        messages.success(request, "Employee and login account deleted.")
        return redirect('employee_list')

    return render(request, 'employees/employee_confirm_delete.html', {
        'employee': employee,
        'current_page': 'dashboard',
    })
