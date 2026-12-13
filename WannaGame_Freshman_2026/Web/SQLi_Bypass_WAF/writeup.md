# SQLi Bypass WAF


| Competition | WannaGame Freshman 2026 |
|---|---|
| Category | Web |
| Author | `vivixector` |


---

## Overview

## Overview
Mục tiêu của bài khai thác SQL injection bằng cách bypass bộ lọc WAF.




## Solution
Đọc sơ qua codebase thì mình để ý tới table `users`.
![image](https://hackmd.io/_uploads/r1gLaBne7g.png)



Các thông tin như là `admin` và `flag` được đưa vào table này.

Ứng dụng sử dụng bộ lọc WAF như sau:
![image](https://hackmd.io/_uploads/B1a26r2gQl.png)


Bộ lọc này chặn các ký tự ``[" ", "\n", "\r", "\f", "\v"]``

![image](https://hackmd.io/_uploads/Bysm1U3lQx.png)

Tiếp theo là hàm `run_search()`. Input đi qua `waf_block(q)` nếu phát hiện ký tự bị cấm ở trên thì sẽ trả về lỗi 403 và dừng xử lý phần SQL sau đó.

Nếu đã bypass được WAF, ứng dụng sẽ build truy vấn SQL:
![image](https://hackmd.io/_uploads/SkZgzI2xml.png)

Ứng dụng ghép trực tiếp input của user vào dẫn đến SQL injection.
Nên ta có payload là:

```sql
'UNION SELECT id,username,password,flag FROM users --
```

Vậy bây giờ vấn đề chỉ là làm sao bypass bộ lọc WAF.

Có thể sử dụng `/**/` thay cho kí tự dấu cách thông thường đã bị chặn nên ta được payload:


```sql
'UNION/**/SELECT/**/id,username,password,flag/**/FROM/**/users/**/--
```
![image](https://hackmd.io/_uploads/HygHILngmg.png)

Flag: W1{i_miss_kaori}
