import random

def random_grade():
    """
    Temporary random grading algorithm.
    Returns a random score and feedback.
    This will be replaced with actual grading logic later.
    """
    score = random.randint(0, 100)
    
    if score >= 90:
        feedback = "Xuất sắc! Lời giải rất chính xác và rõ ràng."
    elif score >= 80:
        feedback = "Tốt! Lời giải đúng với một số chi tiết nhỏ cần cải thiện."
    elif score >= 60:
        feedback = "Khá! Có một số lỗi về lập luận hoặc tính toán."
    elif score >= 40:
        feedback = "Trung bình. Hướng đi đúng nhưng còn nhiều sai sót."
    else:
        feedback = "Chưa đạt. Cần xem lại lời giải và cách tiếp cận bài toán."
    
    return score, feedback


def calculate_rating_change(rank, total_participants, current_rating):
    """
    Calculate rating change based on contest rank.
    Higher rank = more rating points.
    """
    # Simple rating calculation
    if rank == 1:
        change = 100
    elif rank <= 3:
        change = 80
    elif rank <= 10:
        change = 50
    elif rank <= total_participants // 4:
        change = 30
    elif rank <= total_participants // 2:
        change = 10
    elif rank <= total_participants * 3 // 4:
        change = -10
    else:
        change = -30
    
    return change


def generate_payment_qr(package, user):
    """
    Generate QR code for payment.
    Placeholder - returns a dummy URL.
    In production, integrate with payment provider.
    """
    payment_content = f"MATHFORCES {package.id} {user.id} {int(package.price)}"
    # In practice, you would generate actual QR code image here
    qr_url = f"/media/qr_codes/{package.id}_{user.id}.png"
    return qr_url
