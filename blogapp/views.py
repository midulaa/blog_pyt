from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.http import HttpResponseForbidden
from django.conf import settings
import os
from .models import BlogPost
from .models import BlogPost, Comment
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

@login_required
def like_post(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return redirect('home')

@login_required
def add_comment(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)
    if request.method == 'POST':
        content = request.POST['comment']
        Comment.objects.create(post=post, user=request.user, content=content)
    return redirect('home')


# 🏠 Home view with search and category filter
def home(request):
    query = request.GET.get('q')
    category = request.GET.get('category')

    posts = BlogPost.objects.all()

    if query:
        posts = posts.filter(title__icontains=query) | posts.filter(content__icontains=query)

    if category:
        posts = posts.filter(category=category)

    posts = posts.order_by('-created_at')

    return render(request, 'home.html', {
        'posts': posts,
        'query': query or '',
        'selected_category': category or ''
    })


# 👤 Registration view
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})


# ➕ Create a new blog post
@login_required
def create_post(request):
    if request.method == 'POST':
        title = request.POST['title']
        content = request.POST['content']
        category = request.POST['category']
        author = request.user.username
        image = request.FILES.get('image')

        image_path = ''
        if image:
            image_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
            os.makedirs(image_dir, exist_ok=True)
            file_path = os.path.join('uploads', image.name)
            with open(os.path.join(settings.MEDIA_ROOT, file_path), 'wb+') as f:
                for chunk in image.chunks():
                    f.write(chunk)
            image_path = file_path

        BlogPost.objects.create(
            title=title,
            content=content,
            author=author,
            category=category,
            image=image_path
        )
        return redirect('home')
    return render(request, 'create.html')


# ✏️ Edit existing blog post
@login_required
def edit_post(request, post_id):
    post = BlogPost.objects.get(id=post_id)
    if request.user.username != post.author and not request.user.is_superuser:
        return HttpResponseForbidden("You are not allowed to edit this post.")

    if request.method == 'POST':
        post.title = request.POST['title']
        post.content = request.POST['content']
        post.category = request.POST.get('category', post.category)

        new_image = request.FILES.get('image')
        if new_image:
            image_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
            os.makedirs(image_dir, exist_ok=True)
            file_path = os.path.join('uploads', new_image.name)
            with open(os.path.join(settings.MEDIA_ROOT, file_path), 'wb+') as f:
                for chunk in new_image.chunks():
                    f.write(chunk)
            post.image = file_path

        post.save()
        return redirect('home')

    return render(request, 'edit.html', {'post': post})


# 🗑 Delete a blog post
@login_required
def delete_post(request, post_id):
    post = BlogPost.objects.get(id=post_id)
    if request.user.username != post.author and not request.user.is_superuser:
        return HttpResponseForbidden("You are not allowed to delete this post.")
    post.delete()
    return redirect('home')


# 👤 Profile view for logged-in user
@login_required
def profile(request):
    user_posts = BlogPost.objects.filter(author=request.user.username).order_by('-created_at')
    return render(request, 'profile.html', {
        'user': request.user,
        'posts': user_posts
    })
