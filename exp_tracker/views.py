from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.edit import CreateView
from django.utils.safestring import mark_safe
from dateutil.relativedelta import relativedelta
import plotly.express as px

from .models import Account, Expense
from .forms import LiabilityForm

def home(request):
    return render(request, 'home/home.html', {'user': request.user})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})



import plotly.graph_objects as go


def generate_graph(data):
    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=[str(month) for month in data["months"]],
            y=data["expenses"],
            marker_color="#008c41"
        )
    )

    fig.update_layout(
        title="Monthly Expenses",
        height=350,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="black",
        xaxis_title="months",
        yaxis_title="expenses",
        margin=dict(
            l=40,
            r=20,
            t=50,
            b=40
        )
    )

    fig.update_xaxes(
        type="category"
    )

    return fig.to_json()

class ExpenseCreateListView(LoginRequiredMixin, CreateView):
    model = Expense
    form_class = LiabilityForm
    template_name = 'exp_tracker/expense_list.html'
    success_url = '/expenses/'  # Points back to the list cleanly

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)
        
        account, _ = Account.objects.get_or_create(user=self.request.user)
        account.liability_list.add(self.object)
        
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        expenses = Expense.objects.filter(user=user)
        expense_data = {}

        for liability in expenses:
            if liability.long_term and liability.end_date and liability.monthly_expense:
                current_date = liability.date
                # Loop safety check: ensures dates advance incrementally 
                while current_date <= liability.end_date:
                    year_month = current_date.strftime('%Y-%m')
                    expense_data.setdefault(year_month, []).append({
                        'name': liability.name,
                        'amount': liability.monthly_expense,
                        'date': liability.date,
                        'end_date': liability.end_date,
                        'long_term': True
                    })
                    current_date += relativedelta(months=1)
            else:
                year_month = liability.date.strftime('%Y-%m')
                expense_data.setdefault(year_month, []).append({
                    'name': liability.name,
                    'amount': liability.amount,
                    'date': liability.date,
                    'long_term': False
                })

        aggregated_data = [
            {'year_month': key, 'expenses': round(sum(item['amount'] for item in value), 2)} 
            for key, value in expense_data.items()
        ]
        aggregated_data.sort(key=lambda x: x['year_month'])

        graph_data = {
            'months': [item['year_month'] for item in aggregated_data],
            'expenses': [item['expenses'] for item in aggregated_data]
        }
        
        if graph_data['months']:
            chart_json = generate_graph(graph_data)
            context['graph_data'] = mark_safe(chart_json)
        else:
            context['graph_data'] = None

        context['expense_data'] = expense_data
        context['aggregated_data'] = aggregated_data
        context['expense_list'] = expenses
        
        return context
    
def logout_view(request):
    logout(request)
    return redirect('home')