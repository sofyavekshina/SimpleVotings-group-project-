from django.contrib.auth.models import AnonymousUser
from django.shortcuts import render, get_object_or_404
from django.http import Http404
from forms_app.models import FormModel

def voting_page(request):
    ```Отображение голосований, которые он создал с возможностью их сортировки, удаления, создания новой.```
    selected_option = request.GET.get('sort', 'by_date')
    if isinstance(request.user, AnonymousUser):
        raise Http404
    if request.method == 'POST':
        get_params = request.POST.get("sort")
        delete_id = int(request.POST.get("delete_vote"))
        delete_vote = get_object_or_404(FormModel, id=delete_id)
        delete_vote.delete()
        selected_option = get_params
    context = {
        'selected_option': selected_option,
        'user' : request.user,
        'my_votes' : FormModel.objects.filter(author=request.user),
    }
    if selected_option == 'by_date':
        context['my_votes'] = context['my_votes'].order_by("id")
    else:
        context['my_votes'] = context['my_votes'].order_by("name")
    return render(request, 'voting_page.html', context)