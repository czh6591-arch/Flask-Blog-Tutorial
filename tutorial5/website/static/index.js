function like(postId) {
  const likeCount = document.getElementById(`likes-count-${postId}`);
  const likeButton = document.getElementById(`like-button-${postId}`);

  fetch(`/like-post/${postId}`, { method: "POST" })
    .then((res) => res.json())
    .then((data) => {
      if (data.error) {
        // Show error message
        alert(data.error);
        return;
      }
      
      // Update like count
      likeCount.innerHTML = data.likes;
      
      // Update button style
      if (data.liked) {
        likeButton.className = "fas fa-thumbs-up text-primary";
      } else {
        likeButton.className = "far fa-thumbs-up text-muted";
      }
      
      // Show success message
      if (data.action === 'liked') {
        showNotification('Post liked!', 'success');
      } else if (data.action === 'unliked') {
        showNotification('Post unliked!', 'info');
      }
    })
    .catch((e) => {
      alert("Could not process like. Please try again.");
    });
}

function showNotification(message, type) {
  // Create notification element
  const notification = document.createElement('div');
  notification.className = `alert alert-${type} alert-dismissible fade show position-fixed top-20 end-0 me-3`;
  notification.style.zIndex = '9999';
  notification.style.width = '300px';
  
  notification.innerHTML = `
    ${message}
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
  `;
  
  // Add to page
  document.body.appendChild(notification);
  
  // Auto close after 3 seconds
  setTimeout(() => {
    notification.remove();
  }, 3000);
}
