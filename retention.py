def get_retention_recommendation(emp):
    """
    emp: dict chứa thông tin nhân viên
    """

    recommendations = []
    reasons = []

    # ===== Điều kiện rủi ro cao =====
    if emp["Probability"] >= 0.6:
        reasons.append("Xác suất nghỉ việc cao (≥ 60%)")

    if emp["JobSatisfaction"] <= 2:
        reasons.append("Mức độ hài lòng công việc thấp")

    if emp["WorkLifeBalance"] <= 2:
        reasons.append("Cân bằng công việc – cuộc sống thấp")

    if emp["DoesOvertime"] == "Yes":
        reasons.append("Làm thêm giờ thường xuyên")

    if emp["YearsInRole"] <= 1:
        reasons.append("Thời gian đảm nhiệm vị trí ngắn")

    # ===== Nếu có ít nhất 2 yếu tố rủi ro → đề xuất giải pháp =====
    if len(reasons) >= 2:
        recommendations = [
            {
                "title": "Điều chỉnh lương & phúc lợi",
                "actions": [
                    "Xem xét tăng lương theo năng lực",
                    "Thưởng hiệu suất (KPI bonus)",
                    "Hỗ trợ bảo hiểm, phụ cấp đi lại, ăn trưa"
                ]
            },
            {
                "title": "Cân bằng công việc – cuộc sống",
                "actions": [
                    "Giảm OT (Overtime)",
                    "Áp dụng làm việc hybrid / remote",
                    "Linh hoạt giờ làm"
                ]
            },
            {
                "title": "Lộ trình phát triển nghề nghiệp",
                "actions": [
                    "Đào tạo kỹ năng chuyên môn",
                    "Chuyển vị trí phù hợp hơn",
                    "Xây dựng lộ trình thăng tiến rõ ràng"
                ]
            }
        ]

    return reasons, recommendations
