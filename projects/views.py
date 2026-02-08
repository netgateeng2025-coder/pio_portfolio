from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from .models import Project, Rating, Comment, Service, TeamMember
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm


# @login_required – Removed to allow public access to portfolio
def project_list(request):
    projects = Project.objects.all().select_related()
    return render(request, 'projects/project_list.html', {'projects': projects})


from .forms import RatingForm, CommentForm
from django.contrib import messages


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)

    rating_form = RatingForm()
    comment_form = CommentForm()

    if request.method == 'POST':
        if 'submit_rating' in request.POST and request.user.is_authenticated:
            rating_form = RatingForm(request.POST)
            if rating_form.is_valid():
                rating = rating_form.save(commit=False)
                rating.project = project
                rating.user = request.user
                rating.save()
                messages.success(request, "Thank you for your rating!")
                return redirect('project_detail', pk=pk)
            else:
                messages.error(request, "Invalid rating.")

        if 'submit_comment' in request.POST:
            comment_form = CommentForm(request.POST)
            if comment_form.is_valid():
                comment = comment_form.save(commit=False)
                comment.project = project
                comment.save()
                messages.success(request, "Comment posted!")
                return redirect('project_detail', pk=pk)
            else:
                messages.error(request, "Please fill all fields correctly.")

    # Calculate average rating
    from django.db.models import Avg
    avg_rating = project.ratings.aggregate(avg=Avg('stars'))['avg'] or 0
    user_has_rated = False
    user_rating = None
    if request.user.is_authenticated:
        user_rating_obj = project.ratings.filter(user=request.user).first()
        if user_rating_obj:
            user_has_rated = True
            user_rating = user_rating_obj.stars

    return render(request, 'projects/project_detail.html', {
        'project': project,
        'rating_form': rating_form,
        'comment_form': comment_form,
        'avg_rating': round(avg_rating, 1),
        'user_has_rated': user_has_rated,
        'user_rating': user_rating,
        'comments': project.comments.all(),
    })


@login_required
def project_pdf(request, pk):
    project = get_object_or_404(Project, pk=pk)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{project.name}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    p.setFont("Helvetica-Bold", 16)
    p.drawString(2*cm, height - 3*cm, "Pio Samuel Oliha (Network Engineer)")

    p.setFont("Helvetica", 12)
    y = height - 5*cm
    p.drawString(2*cm, y, f"Project: {project.name}")
    y -= 20
    p.drawString(2*cm, y, f"Location: {project.location}")
    y -= 20
    p.drawString(2*cm, y, f"Type: {project.get_project_type_display()}")
    y -= 20
    p.drawString(2*cm, y, f"Status: {project.get_status_display()}")
    y -= 40

    p.drawString(2*cm, y, "Description:")
    y -= 20
    # Very basic text wrapping — improve with Paragraph in real projects
    lines = project.description.split('\n')
    for line in lines:
        if y < 50:
            p.showPage()
            y = height - 3*cm
        p.drawString(2*cm, y, line[:90])  # truncate long lines
        y -= 18

    p.showPage()
    p.save()
    return response


def lan_projects(request):
    projects = Project.objects.filter(project_type='lan')
    return render(request, 'projects/project_list.html', {
        'projects': projects,
        'title': 'LAN Projects'
    })


def cctv_projects(request):
    projects = Project.objects.filter(project_type='cctv')
    return render(request, 'projects/project_list.html', {
        'projects': projects,
        'title': 'CCTV Projects'
    })




import json

def projects_map(request):
    projects = Project.objects.exclude(latitude__isnull=True)\
                              .exclude(longitude__isnull=True)\
                              .values('id', 'name', 'latitude', 'longitude', 'project_type')
    return render(request, 'projects/projects_map.html', {
        'projects_json': json.dumps(list(projects)),
    })


def about(request):
    services = Service.objects.all()
    team_members = TeamMember.objects.all()
    return render(request, 'projects/about.html', {
        'services': services,
        'team_members': team_members,
        'title': 'About Us'
    })

def test_404(request):
    """Temporary view to preview the 404 page"""
    return render(request, '404.html')

def custom_404(request, exception):
    return render(request, '404.html', status=404)

def custom_500(request):
    return render(request, '500.html', status=500)



from .forms import ProjectUpdateForm, StageImageForm, ProjectUpdate, StageImage
from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required # ensure only specific staff/admin users can add updates
def add_project_update(request, pk):
    project = get_object_or_404(Project, pk=pk)
    
    if request.method == 'POST':
        u_form = ProjectUpdateForm(request.POST)
        i_form = StageImageForm(request.POST, request.FILES)
        
        if u_form.is_valid() and i_form.is_valid():
            # Check if stage already exists for this project (optional logic: prevent duplicates)
            # if ProjectUpdate.objects.filter(project=project, stage=u_form.cleaned_data['stage']).exists():
            #     messages.warning(request, "This stage has already been updated.")
            # else:
            
            update = u_form.save(commit=False)
            update.project = project
            update.save()
            
            files = request.FILES.getlist('images')
            for f in files:
                StageImage.objects.create(update=update, image=f)
                
            messages.success(request, f'Project updated to {update.get_stage_display()}!')
            return redirect('project_detail', pk=pk)
    else:
        u_form = ProjectUpdateForm()
        i_form = StageImageForm()
        
    return render(request, 'projects/add_project_update.html', {
        'u_form': u_form,
        'i_form': i_form,
        'project': project
    })

