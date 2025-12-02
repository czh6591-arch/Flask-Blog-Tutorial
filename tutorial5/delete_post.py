from website import create_app, db
from website.models import Post, Like, Comment

app = create_app()

with app.app_context():
    # Delete post with id 1
    post = Post.query.filter_by(id=1).first()
    if post:
        # Delete post's likes
        likes = Like.query.filter_by(post_id=1).all()
        for like in likes:
            db.session.delete(like)

        # Delete post's comments
        comments = Comment.query.filter_by(post_id=1).all()
        for comment in comments:
            db.session.delete(comment)

        # Delete post itself
        db.session.delete(post)
        db.session.commit()
        print('Post deleted.')
    else:
        print('Post not found.')

    # Check database after deletion
    print('\nPosts in database:')
    posts = Post.query.all()
    for post in posts:
        print(f'Post ID: {post.id}, Author: {post.author}, Text: {post.text[:50]}...')

    print('\nLikes in database:')
    likes = Like.query.all()
    for like in likes:
        print(f'Like ID: {like.id}, Author: {like.author}, Post ID: {like.post_id}')

    print('\nComments in database:')
    comments = Comment.query.all()
    for comment in comments:
        print(f'Comment ID: {comment.id}, Author: {comment.author}, Post ID: {comment.post_id}')