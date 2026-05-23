from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
    FormView, TemplateView
)
from django.views.generic.edit import FormMixin
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q
from .models import Album, Photo
from .forms import AlbumForm, PhotoForm
import cloudinary.uploader


# ======================== Authentication Views ========================

class UserRegisterView(FormView):
    """View for user registration."""
    form_class = UserCreationForm
    template_name = 'gallery/register.html'
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        form.save()
        messages.success(self.request, 'Account created successfully! Please log in.')
        return super().form_valid(form)


class UserLoginView(LoginView):
    """View for user login."""
    template_name = 'gallery/login.html'
    redirect_authenticated_user = True
    next_page = 'album_list'


class UserLogoutView(LogoutView):
    """View for user logout."""
    next_page = 'album_list'


# ======================== Album Views ========================

class AlbumListView(ListView):
    """
    Display all public albums and user's own albums.
    """
    model = Album
    template_name = 'gallery/album_list.html'
    context_object_name = 'albums'
    paginate_by = 12

    def get_queryset(self):
        if self.request.user.is_authenticated:
            # Show public albums, owned albums, and collaborated albums
            return Album.objects.filter(
                Q(privacy='public') |
                Q(owner=self.request.user) |
                Q(collaborators=self.request.user)
            ).distinct().order_by('-updated_at')
        else:
            # Show only public albums for anonymous users
            return Album.objects.filter(privacy='public').order_by('-updated_at')


class AlbumDetailView(DetailView):
    """
    Display album details with all photos.
    Permission check: owner, collaborator, or public access.
    """
    model = Album
    template_name = 'gallery/album_detail.html'
    context_object_name = 'album'

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        user = self.request.user
        queryset = Album.objects.all()

        if not user.is_authenticated:
            # Anonymous users can only see public albums
            return queryset.filter(privacy='public')

        # Authenticated users can see public albums, owned, and collaborated albums
        return queryset.filter(
            Q(privacy='public') |
            Q(owner=user) |
            Q(collaborators=user)
        ).distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        album = self.get_object()
        context['photos'] = album.photos.all()
        context['is_owner'] = album.is_owner(self.request.user) if self.request.user.is_authenticated else False
        context['can_edit'] = album.can_edit(self.request.user) if self.request.user.is_authenticated else False
        context['can_delete'] = album.can_delete(self.request.user) if self.request.user.is_authenticated else False
        context['photo_form'] = PhotoForm()
        return context

    def post(self, request, *args, **kwargs):
        """Handle photo upload within album detail."""
        album = self.get_object()

        # Permission check
        if not album.can_edit(request.user):
            messages.error(request, 'You do not have permission to add photos to this album.')
            return self.get(request, *args, **kwargs)

        form = PhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.album = album
            photo.uploaded_by = request.user
            photo.save()
            messages.success(request, 'Photo uploaded successfully!')
            return redirect('album_detail', pk=album.pk)
        else:
            messages.error(request, 'Error uploading photo.')
            return self.get(request, *args, **kwargs)


class AlbumCreateView(LoginRequiredMixin, CreateView):
    """Create a new album (authenticated users only)."""
    model = Album
    form_class = AlbumForm
    template_name = 'gallery/album_form.html'
    success_url = reverse_lazy('album_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, 'Album created successfully!')
        return super().form_valid(form)


class AlbumUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Update an album (owner or collaborator only)."""
    model = Album
    form_class = AlbumForm
    template_name = 'gallery/album_form.html'
    context_object_name = 'album'

    def test_func(self):
        album = self.get_object()
        return album.can_edit(self.request.user)

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to edit this album.')
        return redirect('album_detail', pk=self.get_object().pk)

    def form_valid(self, form):
        messages.success(self.request, 'Album updated successfully!')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('album_detail', kwargs={'pk': self.object.pk})


class AlbumDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Delete an album (owner only)."""
    model = Album
    template_name = 'gallery/album_confirm_delete.html'
    success_url = reverse_lazy('album_list')
    context_object_name = 'album'

    def test_func(self):
        album = self.get_object()
        return album.can_delete(self.request.user)

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to delete this album.')
        return redirect('album_detail', pk=self.get_object().pk)

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Album deleted successfully!')
        return super().delete(request, *args, **kwargs)


# ======================== Photo Views ========================

class PhotoUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Update a photo (uploader or album owner only)."""
    model = Photo
    form_class = PhotoForm
    template_name = 'gallery/photo_form.html'
    context_object_name = 'photo'

    def test_func(self):
        photo = self.get_object()
        return photo.can_edit(self.request.user)

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to edit this photo.')
        return redirect('album_detail', pk=self.get_object().album.pk)

    def form_valid(self, form):
        messages.success(self.request, 'Photo updated successfully!')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('album_detail', kwargs={'pk': self.object.album.pk})


class PhotoDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Delete a photo (uploader or album owner only)."""
    model = Photo
    template_name = 'gallery/photo_confirm_delete.html'
    context_object_name = 'photo'

    def test_func(self):
        photo = self.get_object()
        return photo.can_delete(self.request.user)

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to delete this photo.')
        return redirect('album_detail', pk=self.get_object().album.pk)

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Photo deleted successfully!')
        return super().delete(request, *args, **kwargs)

    def get_success_url(self):
        return reverse_lazy('album_detail', kwargs={'pk': self.object.album.pk})


# ======================== Dashboard Views ========================

class DashboardView(LoginRequiredMixin, TemplateView):
    """Display user's dashboard with their albums and recent activity."""
    template_name = 'gallery/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['owned_albums'] = Album.objects.filter(owner=user).order_by('-updated_at')[:5]
        context['collaborated_albums'] = Album.objects.filter(collaborators=user).order_by('-updated_at')[:5]
        context['recent_photos'] = Photo.objects.filter(uploaded_by=user).order_by('-uploaded_at')[:10]
        context['total_albums'] = Album.objects.filter(owner=user).count()
        context['total_photos'] = Photo.objects.filter(uploaded_by=user).count()
        return context


# ======================== Legacy Views for Backward Compatibility ========================

def gallery_view(request):
    """Legacy view - redirects to album list."""
    return redirect('album_list')


def edit_recipe(request, pk):
    """Legacy view - redirects to photo update."""
    photo = get_object_or_404(Photo, pk=pk)
    return redirect('photo_update', pk=pk)


def delete_recipe(request, pk):
    """Legacy view - redirects to photo delete."""
    photo = get_object_or_404(Photo, pk=pk)
    return redirect('photo_delete', pk=pk)
    return render(request, 'gallery/edit.html', {'form': form, 'photo': photo})

def delete_recipe(request, pk):
    photo = get_object_or_404(RecipePhoto, pk=pk)
    
    if request.method == 'POST':
        title = photo.title

        if photo.image:
            try:
                # Tell Cloudinary to permanently delete the file from their servers
                cloudinary.uploader.destroy(photo.image.public_id)
            except Exception as e:
                print(f"Cloudinary deletion failed: {e}")

        photo.delete()
        messages.success(request, f"'{title}' was completely deleted.")
        return redirect('gallery_home')
    
    return render(request, 'gallery/delete.html', {'photo': photo})