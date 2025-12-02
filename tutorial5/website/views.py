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


@views.route("/delete-post/<id>")
@login_required
def delete_post(id):
    print(f"delete_post function called with id: {id}")
    post = Post.query.filter_by(id=id).first()
    print(f"Post found: {post}")

    if not post:
        flash("Post does not exist.", category='error')
    elif current_user.id != post.author:
        flash('You do not have permission to delete this post.', category='error')
    else:
        # 删除帖子相关的点赞记录
        likes = Like.query.filter_by(post_id=id).all()
        print(f"Likes found: {likes}")
        for like in likes:
            db.session.delete(like)
        
        # 删除帖子相关的评论记录
        comments = Comment.query.filter_by(post_id=id).all()
        print(f"Comments found: {comments}")
        for comment in comments:
            db.session.delete(comment)
        
        # 删除帖子本身
        db.session.delete(post)
        db.session.commit()
        print(f"Post deleted: {post}")
        flash('Post deleted.', category='success')

    return redirect(url_for('views.home'))


@views.route("/posts/<username>")
@login_required
def posts(username):
    user = User.query.filter_by(username=username).first()

    if not user:
        flash('No user with that username exists.', category='error')
        return redirect(url_for('views.home'))

    posts = user.posts
    return render_template("posts.html", user=current_user, posts=posts, username=username)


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


@views.route("/like-post/<post_id>", methods=['POST'])
@login_required
def like(post_id):
    post = Post.query.filter_by(id=post_id).first()
    like = Like.query.filter_by(
        author=current_user.id, post_id=post_id).first()

    if not post:
        return jsonify({'error': 'Post does not exist.'}, 400)
    elif like:
        db.session.delete(like)
        db.session.commit()
    else:
        # 检查当天是否已经点赞过这篇帖子
        from datetime import datetime, date
        today = date.today()
        existing_like_today = Like.query.filter_by(
            author=current_user.id, post_id=post_id
        ).filter(
            Like.date_created >= datetime.combine(today, datetime.min.time())
        ).first()

        if existing_like_today:
            return jsonify({'error': 'You can only like this post once per day.'}, 400)

        like = Like(author=current_user.id, post_id=post_id)
        db.session.add(like)
        db.session.commit()

    return jsonify({"likes": len(post.likes), "liked": current_user.id in map(lambda x: x.author, post.likes)})

@views.route("/profile")
@login_required
def profile():
    # 重定向到当前用户的个人主页
    return redirect(url_for('views.user_profile', username=current_user.username))

@views.route("/user/<username>")
@login_required
def user_profile(username):
    user = User.query.filter_by(username=username).first()

    if not user:
        flash('No user with that username exists.', category='error')
        return redirect(url_for('views.home'))

    # 按时间倒序排列用户的帖子
    posts = Post.query.filter_by(author=user.id).order_by(Post.date_created.desc()).all()

    # 计算每个帖子的评论数
    for post in posts:
        post.comment_count = Comment.query.filter_by(post_id=post.id).count()

    # 计算用户的总点赞数
    total_likes = 0
    for post in posts:
        total_likes += db.session.query(Like).filter_by(post_id=post.id).count()

    return render_template("user_profile.html", user=current_user, profile_user=user, posts=posts, total_likes=total_likes)

@views.route("/search")
@login_required
def search():
    query = request.args.get('query')

    if not query:
        flash('Please enter a search query.', category='error')
        return redirect(url_for('views.home'))

    # 按标题和内容全文匹配搜索
    posts = Post.query.filter(
        (Post.text.ilike(f'%{query}%')) | 
        (User.username.ilike(f'%{query}%'))
    ).join(User, Post.author == User.id).order_by(Post.date_created.desc()).all()

    # 计算每个帖子的评论数
    for post in posts:
        post.comment_count = Comment.query.filter_by(post_id=post.id).count()

    return render_template("search.html", user=current_user, posts=posts, query=query)
