def sc(nums: list[int]):
    a = nums.copy()
    for i in range(1, len(a)):
        tk = a[i]
        j = i - 1
        while j >= 0 and tk > a[j]:
            a[j + 1] = a[j]
            j -= 1   
        a[j + 1] = tk
    return a

def sc(nums: list[int]):
    a = nums.copy()
    for i in range(len(a) - 1, 0, -1):
        for j in range(i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a           
