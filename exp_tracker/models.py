from django.db import models
from django.utils import timezone
from datetime import date
from dateutil.relativedelta import relativedelta

class Account(models.Model):
    name = models.CharField(max_length=100)
    balance = models.FloatField(default=0)
    income = models.FloatField(default=0)
    expense = models.FloatField(default=0)
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    saving_goal = models.FloatField(default=0)
    liability_list = models.ManyToManyField('Expense', blank=True)
    salary = models.FloatField(default=0)

class Expense(models.Model):
    name = models.CharField(max_length=100)
    amount = models.FloatField(default=0)
    date = models.DateField(null=False, default=date.today)
    long_term = models.BooleanField(default=False)
    interest_rate = models.FloatField(default=0, null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    monthly_expense = models.FloatField(default=0, blank=True, null=True)
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)

    def save(self, *args, **kwargs):
        if self.long_term:
            self.monthly_expense = self.calculate_monthly_expense()
        else:
            self.monthly_expense = 0.0  # Reset for one-time expenses
        super(Expense, self).save(*args, **kwargs)

    def calculate_monthly_expense(self):
        if not self.long_term or not self.end_date:
            return 0.0
        
        # Calculate precise calendar month delta
        delta = relativedelta(self.end_date, self.date)
        months = (delta.years * 12) + delta.months
        
        # Guard against zero or negative monthly periods
        if months <= 0:
            return self.amount

        if not self.interest_rate or self.interest_rate == 0:
            return round(self.amount / months, 2)
        else:
            monthly_rate = self.interest_rate / 12 / 100
            # Amortization formula
            monthly_expense = (self.amount * monthly_rate) / (1 - (1 + monthly_rate) ** -months)
            return round(monthly_expense, 2)