from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from .models import Post, User, Comment, Like
from . import db

views = Blueprint("views", __name__)


@views.route("/")
@views.route("/home")
@login_required
def home():
    posts = Post.query.all()
    return render_template("home.html", user=current_user, posts=posts)


@views.route("/create-post", methods=['GET', 'POST'])
@login_required
def create_post():
    if request.method == "POST":
        text = request.form.get('text')

        if not text:
            flash('Post cannot be empty', category='error')
        else:
            post = Post(text=text, author=current_user.id)
            db.session.add(post)
            db.session.commit()
            flash('Post created!', category='success')
            return redirect(url_for('views.home'))

    return render_template('create_post.html', user=current_user)


@views.route("/delete-post/<post_id>")
@login_required
def delete_post(post_id):
    post = Post.query.filter_by(id=post_id).first()

    if not post:
        return jsonify({'error': 'Post does not exist.'}, 400)
    elif current_user.id != post.author:
        return jsonify({'error': 'You do not have permission to delete this post.'}, 403)
    else:
        db.session.delete(post)
        db.session.commit()
        return jsonify({'success': 'Post deleted successfully.'})


@views.route("/posts/<username>")
@login_required
def posts(username):
    user = User.query.filter_by(username=username).first()

    if not user:
        flash('No user with that username exists.', category='error')
        return redirect(url_for('views.home'))

    posts = user.posts
    return render_template("posts.html", user=current_user, posts=posts, username=username)


@views.route("/user/<username>")
@login_required
def user_profile(username):
    user = User.query.filter_by(username=username).first()

    if not user:
        flash('No user with that username exists.', category='error')
        return redirect(url_for('views.home'))

    # Get posts sorted by date descending
    posts = Post.query.filter_by(author=user.id).order_by(Post.date_created.desc()).all()
    
    # Calculate total likes and comments for user's posts
    total_likes = 0
    total_comments = 0
    for post in posts:
        total_likes += len(post.likes)
        total_comments += len(post.comments)
    
    return render_template("user_profile.html", user=current_user, profile_user=user, posts=posts, total_likes=total_likes, total_comments=total_comments)


@views.route("/create-comment/<post_id>", methods=['POST'])
@login_required
def create_comment(post_id):
    text = request.form.get('text')

    if not text:
        flash('Comment cannot be empty.', category='error')
    else:
        post = Post.query.filter_by(id=post_id)
        if post:
            comment = Comment(
                text=text, author=current_user.id, post_id=post_id)
            db.session.add(comment)
            db.session.commit()
        else:
            flash('Post does not exist.', category='error')

    return redirect(url_for('views.home'))


@views.route("/delete-comment/<comment_id>")
@login_required
def delete_comment(comment_id):
    comment = Comment.query.filter_by(id=comment_id).first()

    if not comment:
        flash('Comment does not exist.', category='error')
    elif current_user.id != comment.author and current_user.id != comment.post.author:
        flash('You do not have permission to delete this comment.', category='error')
    else:
        db.session.delete(comment)
        db.session.commit()

    return redirect(url_for('views.home'))


@views.route("/search")
@login_required
def search():
    query = request.args.get('query')
    
    if not query:
        flash('Search query cannot be empty.', category='error')
        return redirect(url_for('views.home'))
    
    # Search posts by title or content (using text field)
    posts = Post.query.filter(Post.text.ilike(f'%{query}%')).order_by(Post.date_created.desc()).all()
    
    return render_template("search.html", user=current_user, posts=posts, query=query)


@views.route("/like-post/<post_id>", methods=['POST'])
@login_required
def like(post_id):
    post = Post.query.filter_by(id=post_id).first()
    like = Like.query.filter_by(
        author=current_user.id, post_id=post_id).first()

    if not post:
        return jsonify({'error': 'Post does not exist.'}, 400)
    elif like:
        # Allow unlike anytime
        db.session.delete(like)
        db.session.commit()
        return jsonify({"likes": len(post.likes), "liked": False, "message": "Unliked successfully"})
    else:
        # Check if user has liked this post today already
        from sqlalchemy import func
        today = func.date(func.now())
        liked_today = Like.query.filter_by(
            author=current_user.id, post_id=post_id
        ).filter(func.date(Like.date_created) == today).first()
        
        if liked_today:
            return jsonify({'error': 'You can only like this post once per day.'}, 400)
        
        like = Like(author=current_user.id, post_id=post_id)
        db.session.add(like)
        db.session.commit()
        return jsonify({"likes": len(post.likes), "liked": True, "message": "Liked successfully"})
