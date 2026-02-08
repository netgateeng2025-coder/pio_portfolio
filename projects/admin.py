from django.contrib import admin
from django import forms
from .models import Project, ProjectImage, Rating, Comment, BeforeAfter, ProjectProgress, ProjectProgressImage, ProjectUpdate, StageImage

class ProjectUpdateInline(admin.TabularInline):
    model = ProjectUpdate
    extra = 0
    readonly_fields = ('created_at',)

class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1

class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    inlines = [ProjectUpdateInline, ProjectImageInline]
    list_display = ('name', 'location', 'status', 'project_type', 'progress', 'created_at')
    list_filter = ('status', 'project_type')
    search_fields = ('name', 'location', 'description')
    readonly_fields = ('progress', 'is_completed')

admin.site.register(ProjectImage)
admin.site.register(Rating)
admin.site.register(Comment)
admin.site.register(BeforeAfter)
class ProjectProgressImageInline(admin.TabularInline):
    model = ProjectProgressImage
    extra = 1

class ProjectProgressAdminForm(forms.ModelForm):
    photos = forms.FileField(widget=MultipleFileInput(attrs={'multiple': True}), required=False, label='Add Multiple Progress Images')

    class Meta:
        model = ProjectProgress
        fields = '__all__'

    def clean_photos(self):
        """
        Bypass default validation for the multi-upload field.
        The actual file handling happens in save_related.
        """
        return self.cleaned_data.get('photos')

@admin.register(ProjectProgress)
class ProjectProgressAdmin(admin.ModelAdmin):
    form = ProjectProgressAdminForm
    inlines = [ProjectProgressImageInline]
    list_display = ('project', 'title', 'progress_date', 'created_at')
    list_filter = ('project', 'progress_date')
    search_fields = ('title', 'description')

    def render_change_form(self, request, context, *args, **kwargs):
        context['is_multipart'] = True
        return super().render_change_form(request, context, *args, **kwargs)

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        photos = request.FILES.getlist('photos')
        if photos:
            for photo in photos:
                ProjectProgressImage.objects.create(project_progress=form.instance, image=photo)

from .models import Service, TeamMember
admin.site.register(Service)
admin.site.register(TeamMember)

