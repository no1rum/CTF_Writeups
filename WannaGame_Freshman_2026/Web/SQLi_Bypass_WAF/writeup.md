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
<img width="957" height="891" alt="image" src="https://github.com/user-attachments/assets/4caeb0dd-729a-4425-a0d9-2dcb1a0c8020" />




Các thông tin như là `admin` và `flag` được đưa vào table này.



Ứng dụng sử dụng bộ lọc WAF như sau:

<img width="515" height="157" alt="image" src="https://github.com/user-attachments/assets/3d184f2f-7211-456b-be2a-4529ecac2fac" />



Bộ lọc này chặn các ký tự ``" ", "\n", "\r", "\f", "\v"``

<img width="1055" height="597" alt="image" src="https://github.com/user-attachments/assets/ccc80bc9-f80b-4d1e-b293-9e1995a87145" />


Tiếp theo là hàm `run_search()`. Input đi qua `waf_block(q)` nếu phát hiện ký tự bị cấm ở trên thì sẽ trả về lỗi 403 và dừng xử lý phần SQL sau đó.

Nếu đã bypass được WAF, ứng dụng sẽ build truy vấn SQL:
<img width="967" height="53" alt="image" src="https://github.com/user-attachments/assets/d371c24f-81b2-48f1-8f05-dcad9c9b47f8" />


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
<img width="1014" height="493" alt="image" src="https://github.com/user-attachments/assets/637373dc-e331-49f3-8378-3262416265e5" />


Flag: W1{i_miss_kaori}
