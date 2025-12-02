from website import create_app
from website.models import Post, Like, Comment

app = create_app()

with app.app_context():
    # 查看数据库中的所有表
    tables = app.extensions['sqlalchemy'].db.engine.table_names()
    print('Tables in database:', tables)
    
    # 查看Post表中的数据
    posts = Post.query.all()
    print('\nPosts in database:')
    for post in posts:
        print(f'Post ID: {post.id}, Author: {post.author}, Text: {post.text[:50]}...')
    
    # 查看Like表中的数据
    likes = Like.query.all()
    print('\nLikes in database:')
    for like in likes:
        print(f'Like ID: {like.id}, Author: {like.author}, Post ID: {like.post_id}')
    
    # 查看Comment表中的数据
    comments = Comment.query.all()
    print('\nComments in database:')
    for comment in comments:
        print(f'Comment ID: {comment.id}, Author: {comment.author}, Post ID: {comment.post_id}')
    
    # 检查Post表和Like表之间的外键约束
    from sqlalchemy import inspect
    inspector = inspect(app.extensions['sqlalchemy'].db.engine)
    foreign_keys = inspector.get_foreign_keys('like')
    print('\nForeign keys in like table:')
    for fk in foreign_keys:
        print(f'Column: {fk["constrained_columns"]}, Foreign table: {fk["referred_table"]}, Foreign column: {fk["referred_columns"]}')
    
    # 检查Post表和Comment表之间的外键约束
    foreign_keys = inspector.get_foreign_keys('comment')
    print('\nForeign keys in comment table:')
    for fk in foreign_keys:
        print(f'Column: {fk["constrained_columns"]}, Foreign table: {fk["referred_table"]}, Foreign column: {fk["referred_columns"]}')
    
    # 检查User表和Post表之间的外键约束
    foreign_keys = inspector.get_foreign_keys('post')
    print('\nForeign keys in post table:')
    for fk in foreign_keys:
        print(f'Column: {fk["constrained_columns"]}, Foreign table: {fk["referred_table"]}, Foreign column: {fk["referred_columns"]}')