from django.core.management.base import BaseCommand
from core.models import Problem


class Command(BaseCommand):
    help = 'Generate detailed PERFECT solution steps (100-point worthy) for all problems'
    
    def handle(self, *args, **kwargs):
        self.stdout.write('Generating perfect solution steps...')
        
        # Manually create perfect solutions for each problem
        solutions = {
            1: {  # Phương trình bậc hai: x² - 5x + 6 = 0
                "steps": [
                    {"id": 1, "text": "Xác định hệ số: $a = 1$, $b = -5$, $c = 6$"},
                    {"id": 2, "text": "Phân tích: $x^2 - 5x + 6 = (x - 2)(x - 3) = 0$"},
                    {"id": 3, "text": "Giải: $x - 2 = 0$ hoặc $x - 3 = 0$"},
                    {"id": 4, "text": "Vậy phương trình có 2 nghiệm: $x_1 = 2$, $x_2 = 3$"}
                ]
            },
            2: {  # BĐT AM-GM: a + b ≥ 2√(ab)
                "steps": [
                    {"id": 1, "text": "Cho $a, b > 0$, cần chứng minh $a + b \\geq 2\\sqrt{ab}$"},
                    {"id": 2, "text": "Xét hiệu: $(\\sqrt{a} - \\sqrt{b})^2 \\geq 0$ với mọi $a, b > 0$"},
                    {"id": 3, "text": "Khai triển: $a - 2\\sqrt{ab} + b \\geq 0$"},
                    {"id": 4, "text": "Suy ra: $a + b \\geq 2\\sqrt{ab}$ (đpcm). Dấu '=' xảy ra khi $a = b$"}
                ]
            },
            3: {  # Tổng dãy số: 1 + 2 + ... + 100
                "steps": [
                    {"id": 1, "text": "Cần tính $S = 1 + 2 + 3 + ... + 100$"},
                    {"id": 2, "text": "Áp dụng công thức: $S = \\frac{n(n+1)}{2}$ với $n = 100$"},
                    {"id": 3, "text": "Tính: $S = \\frac{100 \\times 101}{2} = \\frac{10100}{2} = 5050$"},
                    {"id": 4, "text": "Vậy tổng cần tìm là $S = 5050$"}
                ]
            },
            4: {  # Đạo hàm: y = sin(2x + 1)
                "steps": [
                    {"id": 1, "text": "Cho $y = \\sin(2x + 1)$, cần tính $y'$"},
                    {"id": 2, "text": "Áp dụng công thức đạo hàm hàm hợp: $(\\sin u)' = u' \\cdot \\cos u$"},
                    {"id": 3, "text": "Với $u = 2x + 1 \\Rightarrow u' = 2$"},
                    {"id": 4, "text": "Vậy $y' = 2\\cos(2x + 1)$"}
                ]
            },
            5: {  # Tích phân: ∫₀¹ x² dx
                "steps": [
                    {"id": 1, "text": "Cần tính $I = \\int_0^1 x^2 dx$"},
                    {"id": 2, "text": "Tìm nguyên hàm: $\\int x^2 dx = \\frac{x^3}{3} + C$"},
                    {"id": 3, "text": "Áp dụng công thức Newton-Leibniz: $I = \\left[\\frac{x^3}{3}\\right]_0^1$"},
                    {"id": 4, "text": "Tính: $I = \\frac{1^3}{3} - \\frac{0^3}{3} = \\frac{1}{3}$"}
                ]
            },
            6: {  # Thể tích lập phương cạnh 5cm
                "steps": [
                    {"id": 1, "text": "Cho khối lập phương có cạnh $a = 5$ cm"},
                    {"id": 2, "text": "Áp dụng công thức: $V = a^3$"},
                    {"id": 3, "text": "Tính: $V = 5^3 = 125$ cm³"},
                    {"id": 4, "text": "Vậy thể tích khối lập phương là 125 cm³"}
                ]
            },
            7: {  # Số phức: z = (1+i)²
                "steps": [
                    {"id": 1, "text": "Cho $z = (1 + i)^2$, cần tìm phần thực và phần ảo"},
                    {"id": 2, "text": "Khai triển: $z = 1^2 + 2 \\cdot 1 \\cdot i + i^2$"},
                    {"id": 3, "text": "Với $i^2 = -1$, ta có: $z = 1 + 2i - 1 = 2i$"},
                    {"id": 4, "text": "Vậy phần thực = 0, phần ảo = 2"}
                ]
            },
            8: {  # Xác suất: tung 2 xúc xắc, tổng = 7
                "steps": [
                    {"id": 1, "text": "Không gian mẫu: $|\\Omega| = 6 \\times 6 = 36$ (kết quả)"},
                    {"id": 2, "text": "Biến cố A: tổng = 7. Các cặp: (1,6), (2,5), (3,4), (4,3), (5,2), (6,1)"},
                    {"id": 3, "text": "Số phần tử của A: $|A| = 6$"},
                    {"id": 4, "text": "Xác suất: $P(A) = \\frac{|A|}{|\\Omega|} = \\frac{6}{36} = \\frac{1}{6}$"}
                ]
            },
            9: {  # Logarit: log₂(8)
                "steps": [
                    {"id": 1, "text": "Cần tính $\\log_2(8)$"},
                    {"id": 2, "text": "Đặt $x = \\log_2(8) \\Rightarrow 2^x = 8$"},
                    {"id": 3, "text": "Vì $8 = 2^3$, suy ra $2^x = 2^3$"},
                    {"id": 4, "text": "Vậy $x = 3$, tức $\\log_2(8) = 3$"}
                ]
            },
            10: {  # Hệ phương trình: x + y = 5, x - y = 1
                "steps": [
                    {"id": 1, "text": "Cho hệ: $\\begin{cases} x + y = 5 \\\\ x - y = 1 \\end{cases}$"},
                    {"id": 2, "text": "Cộng 2 phương trình: $2x = 6 \\Rightarrow x = 3$"},
                    {"id": 3, "text": "Thay $x = 3$ vào phương trình thứ nhất: $3 + y = 5 \\Rightarrow y = 2$"},
                    {"id": 4, "text": "Vậy nghiệm của hệ là $(x, y) = (3, 2)$"}
                ]
            },
            11: {  # Tam giác vuông: AB=10, AC=6, BC=?
                "steps": [
                    {"id": 1, "text": "Cho tam giác ABC vuông tại C, $AB = 10$ cm, $AC = 6$ cm"},
                    {"id": 2, "text": "Áp dụng định lý Pythagore: $AB^2 = AC^2 + BC^2$"},
                    {"id": 3, "text": "Tính: $BC^2 = AB^2 - AC^2 = 100 - 36 = 64$"},
                    {"id": 4, "text": "Vậy $BC = \\sqrt{64} = 8$ cm"}
                ]
            },
            12: {  # Tổ hợp: C(5,2)
                "steps": [
                    {"id": 1, "text": "Cần tính $C_5^2$"},
                    {"id": 2, "text": "Áp dụng công thức: $C_n^k = \\frac{n!}{k!(n-k)!}$"},
                    {"id": 3, "text": "Tính: $C_5^2 = \\frac{5!}{2! \\cdot 3!} = \\frac{5 \\times 4}{2 \\times 1} = \\frac{20}{2} = 10$"},
                    {"id": 4, "text": "Vậy $C_5^2 = 10$"}
                ]
            }
        }
        
        updated = 0
        for problem in Problem.objects.all():
            if problem.id in solutions:
                problem.solution_steps = solutions[problem.id]
                problem.save()
                updated += 1
                self.stdout.write(f'  [OK] Problem {problem.id}')
        
        self.stdout.write(self.style.SUCCESS(f'\nUpdated {updated} problems with perfect solutions!'))
