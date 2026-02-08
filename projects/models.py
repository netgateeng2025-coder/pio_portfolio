from django.db import models
from django.contrib.auth.models import User
from PIL import Image, ImageDraw
from pathlib import Path


class Project(models.Model):
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    PROJECT_TYPE_CHOICES = [
        ('lan', 'LAN'),
        ('cctv', 'CCTV'),
        ('electrical', 'Electrical'),
    ]

    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    project_type = models.CharField(max_length=10, choices=PROJECT_TYPE_CHOICES)
    progress = models.IntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Project'
        verbose_name_plural = 'Projects'

    def __str__(self):
        return self.name

    @property
    def thumbnail(self):
        """Returns the first image associated with this project for use as a thumbnail."""
        first_img = self.images.first()
        if first_img:
            return first_img.image
        return None

    def update_progress(self):
        # Calculate progress based on completed stages
        total_progress = 0
        updates = self.updates.all()
        stages_done = set()
        
        for update in updates:
            if update.stage not in stages_done:
                total_progress += update.get_stage_percentage()
                stages_done.add(update.stage)
        
        # Cap at 100
        self.progress = min(100, total_progress)
        
        if self.progress == 100:
            self.is_completed = True
            self.status = 'completed'
        
        self.save()

class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='projects/images/%Y/%m/%d/')
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['uploaded_at']

    def __str__(self):
        return f"Image for {self.project.name}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Add watermark only if image exists
        if self.image and Path(self.image.path).exists():
            try:
                img = Image.open(self.image.path).convert('RGB')
                draw = ImageDraw.Draw(img)
                text = "Pio Samuel Oliha - Network Engineer"
                text_width, text_height = 380, 30  # approximate
                width, height = img.size
                draw.text(
                    (width - text_width - 20, height - text_height - 10),
                    text,
                    fill=(255, 255, 255, 180)  # semi-transparent white
                )
                img.save(self.image.path, quality=85)
            except Exception as e:
                print(f"Watermark failed for {self.image}: {e}")


# Add to Rating model (replace existing Rating class)
class Rating(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='ratings')
    stars = models.PositiveSmallIntegerField(default=0)  # we'll validate 1-5
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['project', 'user'], name='unique_user_project_rating')
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.stars}★ by {self.user} for {self.project}"


class Comment(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=100)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Comment by {self.name} on {self.project}"


class BeforeAfter(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='before_after')
    before_image = models.ImageField(upload_to='before_after/%Y/%m/%d/')
    after_image = models.ImageField(upload_to='before_after/%Y/%m/%d/')
    caption = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Before/After for {self.project.name}"


class ProjectProgress(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='legacy_progress')
    title = models.CharField(max_length=200)
    description = models.TextField()
    progress_date = models.DateField(auto_now_add=False)  # better control
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['progress_date', 'created_at']
        verbose_name_plural = "Project Progress"

    def __str__(self):
        return f"{self.project.name} – {self.title}"


class ProjectProgressImage(models.Model):
    project_progress = models.ForeignKey(ProjectProgress, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='projects/progress/%Y/%m/%d/')
    caption = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.project_progress.title}"


class Service(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=50, help_text="CSS class for FontAwesome icon (e.g., 'fas fa-server')")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class TeamMember(models.Model):
    name = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    photo = models.ImageField(upload_to='team/%Y/%m/')
    bio = models.TextField()
    linkedin_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class ProjectUpdate(models.Model):
    STAGE_CHOICES = [
        ('cable_pulling', 'Cable Pulling (20%)'),
        ('termination', 'Data Points Termination (30%)'),
        ('testing', 'Testing & Labeling (40%)'),
        ('completed', 'Completed (10%)'),
    ]
    
    STAGE_PERCENTAGES = {
        'cable_pulling': 20,
        'termination': 30,
        'testing': 40,
        'completed': 10,
    }

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='updates')
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.project.name} - {self.get_stage_display()}"

    def get_stage_percentage(self):
        return self.STAGE_PERCENTAGES.get(self.stage, 0)
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.project.update_progress()


class StageImage(models.Model):
    update = models.ForeignKey(ProjectUpdate, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='projects/updates/%Y/%m/%d/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['uploaded_at']

    def __str__(self):
        return f"Image for {self.update}"

