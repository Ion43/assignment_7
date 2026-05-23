from django.contrib import admin
from .models import Album, Photo


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'privacy', 'created_at', 'photo_count')
    list_filter = ('privacy', 'created_at', 'updated_at')
    search_fields = ('title', 'description', 'owner__username')
    readonly_fields = ('created_at', 'updated_at')
    filter_horizontal = ('collaborators',)
    fieldsets = (
        ('Album Information', {
            'fields': ('title', 'description', 'owner')
        }),
        ('Sharing Settings', {
            'fields': ('privacy', 'collaborators')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def photo_count(self, obj):
        return obj.photos.count()
    photo_count.short_description = 'Photos'

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            qs = qs.filter(owner=request.user)
        return qs


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ('title', 'album', 'uploaded_by', 'uploaded_at')
    list_filter = ('album', 'uploaded_at', 'updated_at')
    search_fields = ('title', 'description', 'album__title', 'uploaded_by__username')
    readonly_fields = ('uploaded_at', 'updated_at')
    fieldsets = (
        ('Photo Information', {
            'fields': ('title', 'description', 'image')
        }),
        ('Album & Uploader', {
            'fields': ('album', 'uploaded_by')
        }),
        ('Metadata', {
            'fields': ('uploaded_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            qs = qs.filter(uploaded_by=request.user)
        return qs