from django.shortcuts import render

def voting_page(request):
    selected_option = request.GET.get('sort', 'by_date')
    context = {
        'selected_option': selected_option,
        'user' : request.user,
        'my_votes' : (
            {
                'name' : 'vote1',
                'creation_date' : '11.11.1111',
            },
            {
                'name' : 'vote2',
                'creation_date' : '22.22.2222',
            },
            {
                'name' : 'vote3',
                'creation_date' : '33.33.3333',
            }
        ),
    }
    if request.method == 'POST':
        pass
    if request.method == "GET":
        pass
    return render(request, 'voting_page.html', context)