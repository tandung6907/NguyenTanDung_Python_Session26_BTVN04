"""
PHÂN TÍCH THIẾT KẾ HỆ THỐNG

1. Vai trò của Abstract Base Class - lớp Equipment:
   - Equipment đóng vai trò là "khuôn mẫu hợp đồng" (contract) cho mọi loại trang bị
     trong game. Nó không chứa logic tính sát thương cụ thể, mà chỉ ép buộc: bất kỳ
     lớp con nào muốn trở thành một loại trang bị hợp lệ đều PHẢI tự định nghĩa
     calculate_total_damage() theo công thức riêng của mình.
   - @abstractmethod giúp ngăn chặn lỗi "quên ghi đè hàm" của lập trình viên hậu bối.
     Ví dụ sau này có người tạo lớp Bow(Equipment) nhưng quên viết
     calculate_total_damage(), Python sẽ báo TypeError NGAY KHI khởi tạo Bow(...)
     (Fail Fast), thay vì để chương trình chạy trót lọt rồi crash giữa game lúc
     hệ thống matchmaking/chiến đấu gọi đến hàm đó (giống lỗi NotImplementedError
     thủ công bị phát hiện quá muộn).

2. Multiple Inheritance & MRO của lớp MagicSword(Weapon, MagicMixin):
   - Thứ tự phân giải phương thức (Method Resolution Order) thực tế theo C3
     linearization của Python là:
         MagicSword -> Weapon -> Equipment -> ABC -> MagicMixin -> object
     (đã in kiểm chứng bằng MagicSword.__mro__ khi viết code: ['MagicSword',
     'Weapon', 'Equipment', 'ABC', 'MagicMixin', 'object']).
   - Vì Weapon.__init__ và MagicMixin.__init__ có danh sách tham số khác nhau và
     không được viết theo kiểu "cooperative super()" (tức không tự động chuyền
     tham số dư cho lớp tiếp theo trong MRO), nếu dùng super().__init__(...) một
     cách ngây thơ trong MagicSword sẽ CHỈ gọi tới Weapon.__init__ (lớp đứng kế
     tiếp theo MRO) mà KHÔNG gọi tới MagicMixin.__init__ -> thiếu mất magic_power
     (đúng như Bẫy 3 cảnh báo).
   - Giải pháp an toàn và rõ ràng nhất là gọi TRỰC TIẾP từng hàm __init__ của lớp
     cha bằng tên lớp, không dùng super():
         Weapon.__init__(self, name, base_damage, upgrade_level)
         MagicMixin.__init__(self, magic_power)
     Cách này không phụ thuộc vào MRO, đảm bảo cả 2 nhóm thuộc tính (của Weapon
     và của MagicMixin) đều được khởi tạo đầy đủ, tránh đúng lỗi mà Bẫy 3 mô tả.

3. Tính Đa hình (Polymorphism) ở Chức năng 1 (Xem kho vũ khí):
   - Vòng lặp duyệt qua inventory gọi đồng nhất item.calculate_total_damage()
     cho TẤT CẢ các phần tử, dù phần tử đó là Weapon hay MagicSword.
   - Python tự động chọn đúng phiên bản hàm calculate_total_damage() tương ứng
     với class thật của từng object tại runtime (late binding) - đây chính là
     Duck Typing/Đa hình: vòng lặp không cần if/else kiểm tra "đây là Weapon hay
     MagicSword" mà vẫn ra kết quả đúng cho từng loại.

4. Pseudocode cho __add__ trong lớp Weapon (Dung hợp vũ khí):
       function __add__(self, other):
           if other is not an instance of Equipment:
               print lỗi "Chỉ có thể dung hợp/so sánh giữa các trang bị!"
               return None                      # không crash chương trình
           new_name <- "Fusion(" + self.name + " + " + other.name + ")"
           new_base_damage <- self.base_damage + other.base_damage
           new_upgrade_level <- self.upgrade_level + other.upgrade_level
           return new Weapon(new_name, new_base_damage, new_upgrade_level)

     - Tham số nhận vào: other (đối tượng phía bên phải dấu +, kỳ vọng là một
       Equipment/Weapon khác).
     - Kiểu dữ liệu trả về: một đối tượng Weapon mới (hoặc None nếu other không
       hợp lệ, để chương trình không bị crash theo đúng yêu cầu Bẫy 2).
     - Ghi chú: mục mô tả lớp Weapon ở đầu đề chỉ nói "cộng gộp upgrade_level",
       nhưng phần ví dụ minh họa chi tiết ở Chức năng 5 lại tính cả
       "Base damage mới = 100 + 120 = 220", nên code dưới đây cộng gộp CẢ
       base_damage và upgrade_level để khớp đúng với ví dụ số liệu minh họa.
"""

from abc import ABC, abstractmethod


class Equipment(ABC):
    """Lớp trừu tượng (khuôn mẫu) cho mọi loại trang bị trong game."""

    @abstractmethod
    def calculate_total_damage(self):
        """Tính sát thương tổng - mỗi loại trang bị tự định nghĩa riêng."""
        pass


class Weapon(Equipment):
    """Vũ khí vật lý cơ bản."""

    def __init__(self, name, base_damage, upgrade_level=0):
        self.name = name
        self.base_damage = base_damage
        self.upgrade_level = upgrade_level

    def calculate_total_damage(self):
        """Sát thương tổng = base_damage + upgrade_level x 10."""
        return self.base_damage + self.upgrade_level * 10

    def get_type_name(self):
        """Trả về tên loại trang bị dựa theo class thực tế."""
        return self.__class__.__name__

    def __gt__(self, other):
        """Nạp chồng >: so sánh sát thương tổng. Bẫy 2: chặn so sánh với số."""
        if not isinstance(other, Equipment):
            print("Chỉ có thể dung hợp/so sánh giữa các trang bị!")
            return False
        return self.calculate_total_damage() > other.calculate_total_damage()

    def __add__(self, other):
        """Nạp chồng +: dung hợp 2 vũ khí thành 1 Weapon mới.
        Bẫy 2: chặn cộng với số, tránh crash chương trình."""
        if not isinstance(other, Equipment):
            print("Chỉ có thể dung hợp/so sánh giữa các trang bị!")
            return None
        new_name = f"Fusion({self.name} + {other.name})"
        new_base_damage = self.base_damage + other.base_damage
        new_upgrade_level = self.upgrade_level + other.upgrade_level
        return Weapon(new_name, new_base_damage, new_upgrade_level)


class MagicMixin:
    """Mixin cung cấp thuộc tính phép thuật, không đứng độc lập."""

    def __init__(self, magic_power):
        self.magic_power = magic_power

    def cast_glow(self):
        """In ra thông báo vũ khí phát sáng phép thuật."""
        print(f"✨ {self.name} phát sáng rực rỡ với năng lượng phép thuật!")


class MagicSword(Weapon, MagicMixin):
    """Kiếm ma thuật - đa kế thừa từ Weapon và MagicMixin."""

    def __init__(self, name, base_damage, upgrade_level, magic_power):
        # Gọi trực tiếp __init__ của từng lớp cha theo tên lớp (không dùng
        # super()) để đảm bảo cả Weapon và MagicMixin đều được khởi tạo đủ.
        Weapon.__init__(self, name, base_damage, upgrade_level)
        MagicMixin.__init__(self, magic_power)

    def calculate_total_damage(self):
        """Sát thương tổng = base_damage + upgrade_level x 10 + magic_power."""
        return self.base_damage + self.upgrade_level * 10 + self.magic_power


def input_positive_number(prompt, value_type=int):
    """Đọc số từ bàn phím, trả về None nếu sai kiểu hoặc <= 0 (kèm thông báo)."""
    raw = input(prompt)
    try:
        value = value_type(raw)
    except ValueError:
        print("Giá trị không hợp lệ, vui lòng nhập số!")
        return None
    if value <= 0:
        print("Giá trị phải lớn hơn 0!")
        return None
    return value


def display_inventory(inventory):
    """Chức năng 1: Hiển thị toàn bộ kho vũ khí (thể hiện tính Đa hình)."""
    print("\n--- KHO VŨ KHÍ CỦA NGƯỜI CHƠI ---")
    if not inventory:
        print("Kho vũ khí hiện đang trống.")
        print("Vui lòng rèn vũ khí bằng Chức năng 2 hoặc Chức năng 3.")
        return

    header = f"{'STT':<5} | {'Tên vũ khí':<25} | {'Loại':<12} | {'Cấp':<5} | {'Sát thương tổng'}"
    print(header)
    print("-" * len(header))
    for index, item in enumerate(inventory, start=1):
        # Gọi đồng nhất calculate_total_damage() cho mọi loại trang bị (Đa hình)
        print(f"{index:<5} | {item.name:<25} | {item.get_type_name():<12} | "
              f"{item.upgrade_level:<5} | {item.calculate_total_damage():.0f}")
    print("-" * len(header))


def forge_weapon(inventory):
    """Chức năng 2: Rèn vũ khí vật lý (tạo Weapon)."""
    print("\n--- RÈN VŨ KHÍ VẬT LÝ ---")
    name = input("Nhập tên vũ khí: ").strip().title()

    base_damage = input_positive_number("Nhập sát thương gốc: ")
    if base_damage is None:
        return

    upgrade_level = input_positive_number("Nhập cấp cường hóa: ")
    if upgrade_level is None:
        return

    new_weapon = Weapon(name, base_damage, upgrade_level)
    inventory.append(new_weapon)

    print("\n>> Rèn vũ khí vật lý thành công!")
    print(f"Tên vũ khí: {new_weapon.name}")
    print(f"Loại: {new_weapon.get_type_name()}")
    print(f"Cấp cường hóa: {new_weapon.upgrade_level}")
    print(f"Sát thương tổng: {new_weapon.calculate_total_damage():.0f}")


def forge_magic_sword(inventory):
    """Chức năng 3: Rèn kiếm ma thuật (tạo MagicSword)."""
    print("\n--- RÈN KIẾM MA THUẬT ---")
    name = input("Nhập tên kiếm ma thuật: ").strip().title()

    base_damage = input_positive_number("Nhập sát thương gốc: ")
    if base_damage is None:
        return

    upgrade_level = input_positive_number("Nhập cấp cường hóa: ")
    if upgrade_level is None:
        return

    magic_power = input_positive_number("Nhập sức mạnh phép thuật: ")
    if magic_power is None:
        return

    new_sword = MagicSword(name, base_damage, upgrade_level, magic_power)
    inventory.append(new_sword)

    print("\n>> Rèn kiếm ma thuật thành công!")
    print(f"Tên vũ khí: {new_sword.name}")
    print(f"Loại: {new_sword.get_type_name()}")
    print(f"Cấp cường hóa: {new_sword.upgrade_level}")
    print(f"Sát thương gốc: {new_sword.base_damage}")
    print(f"Sức mạnh phép thuật: {new_sword.magic_power}")
    print(f"Sát thương tổng: {new_sword.calculate_total_damage():.0f}")
    new_sword.cast_glow()


def evaluate_weapons(inventory):
    """Chức năng 4: Thẩm định (so sánh) 2 vũ khí đầu tiên bằng toán tử >."""
    print("\n--- THẨM ĐỊNH VŨ KHÍ ---")
    if len(inventory) < 2:
        print("Cần ít nhất 2 vũ khí trong kho để thẩm định!")
        return

    item1, item2 = inventory[0], inventory[1]

    print("Vũ khí thứ nhất:")
    print(f"{item1.name} | Loại: {item1.get_type_name()} | "
          f"Sát thương: {item1.calculate_total_damage():.0f}")
    print("Vũ khí thứ hai:")
    print(f"{item2.name} | Loại: {item2.get_type_name()} | "
          f"Sát thương: {item2.calculate_total_damage():.0f}")

    # So sánh bằng toán tử > đã nạp chồng qua __gt__
    if item1 > item2:
        print(f"Kết quả: {item1.name} mạnh hơn {item2.name}.")
    elif item2 > item1:
        print(f"Kết quả: {item2.name} mạnh hơn {item1.name}.")
    else:
        print("Kết quả: Hai vũ khí có sức mạnh ngang nhau.")


def fuse_weapons(inventory):
    """Chức năng 5: Dung hợp 2 vũ khí đầu tiên bằng toán tử +."""
    print("\n--- DUNG HỢP VŨ KHÍ ---")
    if len(inventory) < 2:
        print("Cần ít nhất 2 vũ khí trong kho để dung hợp!")
        return

    item1, item2 = inventory[0], inventory[1]
    print("Đang dung hợp 2 vũ khí đầu tiên trong kho...\n")
    print(f"Vũ khí 1: {item1.name} | Cấp: {item1.upgrade_level} | "
          f"Sát thương gốc: {item1.base_damage}")
    print(f"Vũ khí 2: {item2.name} | Cấp: {item2.upgrade_level} | "
          f"Sát thương gốc: {item2.base_damage}")

    # Dung hợp bằng toán tử + đã nạp chồng qua __add__
    new_weapon = item1 + item2
    if new_weapon is None:
        return

    inventory.remove(item1)
    inventory.remove(item2)
    inventory.append(new_weapon)

    print("\n>> Dung hợp vũ khí thành công!")
    print(f"Đã xóa khỏi kho: {item1.name}")
    print(f"Đã xóa khỏi kho: {item2.name}")
    print(f"\nVũ khí mới: {new_weapon.name}")
    print(f"Loại: {new_weapon.get_type_name()}")
    print(f"Cấp cường hóa: {new_weapon.upgrade_level}")
    print(f"Sát thương tổng: {new_weapon.calculate_total_damage():.0f}")


def main():
    """Vòng lặp menu chính của Lò Rèn Vũ Khí Rikkei Studios."""
    inventory = []
    menu_text = (
        "\n===== LÒ RÈN VŨ KHÍ RIKKEI STUDIOS ===================\n"
        "1. Xem kho vũ khí & Sát thương tổng\n"
        "2. Rèn Vũ khí Vật lý (Tạo Weapon)\n"
        "3. Rèn Kiếm Ma Thuật (Tạo MagicSword)\n"
        "4. Thẩm định vũ khí (So sánh lớn hơn)\n"
        "5. Dung hợp vũ khí (Cộng dồn cấp độ)\n"
        "6. Thoát game\n"
        "======================================================"
    )

    while True:
        print(menu_text)
        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            display_inventory(inventory)
        elif choice == "2":
            forge_weapon(inventory)
        elif choice == "3":
            forge_magic_sword(inventory)
        elif choice == "4":
            evaluate_weapons(inventory)
        elif choice == "5":
            fuse_weapons(inventory)
        elif choice == "6":
            print("Thoát Lò Rèn. Hẹn gặp lại Anh hùng!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng chọn lại!")


if __name__ == "__main__":
    main()