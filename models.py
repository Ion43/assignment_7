from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from cloudinary.models import CloudinaryField


class Album(models.Model):
    """
    Album model for organizing photos.
    Supports role-based access control through owner and collaborators.
    """
    PRIVACY_CHOICES = [
        ('private', 'Private'),
        ('public', 'Public'),
        ('shared', 'Shared'),
    ]

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='albums')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    privacy = models.CharField(max_length=10, choices=PRIVACY_CHOICES, default='private')
    collaborators = models.ManyToManyField(User, related_name='collaborated_albums', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        permissions = [
            ('can_share_album', 'Can share album with other users'),
            ('can_delete_others_photo', 'Can delete photos in shared albums'),
        ]

    def __str__(self):
        return self.title

    def is_owner(self, user):
        """Check if user is the album owner."""
        return self.owner == user

    def is_collaborator(self, user):
        """Check if user is a collaborator."""
        return user in self.collaborators.all()

    def can_edit(self, user):
        """Check if user can edit this album."""
        return self.is_owner(user) or self.is_collaborator(user)

    def can_delete(self, user):
        """Check if user can delete this album."""
        return self.is_owner(user)


class Photo(models.Model):
    """
    Photo model representing individual images in an album.
    Linked to albums and owners for RBAC.
    """
    album = models.ForeignKey(Album, on_delete=models.CASCADE, related_name='photos')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='photos')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image = CloudinaryField()
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.title

    def can_edit(self, user):
        """Check if user can edit this photo."""
        return (
            self.uploaded_by == user or
            self.album.is_owner(user) or
            (self.album.is_collaborator(user) and user.has_perm('gallery.can_delete_others_photo'))
        )

    def can_delete(self, user):
        """Check if user can delete this photo."""
        return (
            self.uploaded_by == user or
            self.album.is_owner(user) or
            (self.album.is_collaborator(user) and user.has_perm('gallery.can_delete_others_photo'))
        )