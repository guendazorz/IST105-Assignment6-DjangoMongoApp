from django.shortcuts import render, redirect
from .forms import NumbersForm
from pymongo import MongoClient
import os

MONGO_HOST = os.environ.get('MONGO_HOST', '127.0.0.1')
MONGO_PORT = int(os.environ.get('MONGO_PORT', '27017'))
MONGO_DB   = os.environ.get('MONGO_DB', 'assignment6')
MONGO_COL  = os.environ.get('MONGO_COL', 'entries')

def get_collection():
    client = MongoClient(host=MONGO_HOST, port=MONGO_PORT)
    return client[MONGO_DB][MONGO_COL]

def home(request):
    return render(request, 'bitwise/form.html', {'form': NumbersForm()})

def submit_numbers(request):
    if request.method != 'POST':
        return redirect('home')

    form = NumbersForm(request.POST)
    if not form.is_valid():
        return render(request, 'bitwise/form.html',
                      {'form': form, 'error': 'Invalid input.'})

    vals = [form.cleaned_data[k] for k in ['a','b','c','d','e']]
    negatives = [x for x in vals if x < 0]
    avg = sum(vals)/5
    avg_over_50 = avg > 50
    positives_count = sum(1 for x in vals if x > 0)
    even_odd = [{'value': x, 'as_int': int(x),
                 'parity': ('even' if (int(x) & 1) == 0 else 'odd')}
                for x in vals]
    gt10_sorted = sorted([x for x in vals if x > 10])

    result = {
        'original_values': vals,
        'gt10_sorted': gt10_sorted,
        'average': avg,
        'avg_over_50': avg_over_50,
        'positives_count': positives_count,
        'negatives_found': negatives,
        'even_odd': even_odd,
    }

    try:
        ins = get_collection().insert_one({'input': vals, 'result': result})
        mongo_status = f"Saved to MongoDB with _id={ins.inserted_id}"
    except Exception as e:
        mongo_status = f"Could not save to MongoDB: {e}"

    return render(request, 'bitwise/results.html',
                  {'result': result, 'mongo_status': mongo_status})

def view_entries(request):
    try:
        docs = list(get_collection().find().sort('_id', -1).limit(50))
        err = None
    except Exception as e:
        docs, err = [], str(e)
    return render(request, 'bitwise/entries.html', {'docs': docs, 'error': err})
