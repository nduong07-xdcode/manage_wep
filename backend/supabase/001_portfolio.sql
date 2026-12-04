begin;

create table if not exists public.portfolio_projects (
    code text primary key,
    name text not null default '',
    description text not null default '',
    status text not null default '',
    url text not null default '' check (url = '' or url ~ '^https?://')
);

create table if not exists public.portfolio_profile (
    id integer primary key check (id = 1),
    name text not null default '',
    bio text not null default '',
    email text not null default '',
    github text not null default '' check (github = '' or github ~ '^https?://')
);

alter table public.portfolio_projects enable row level security;
alter table public.portfolio_profile enable row level security;
revoke all on public.portfolio_projects, public.portfolio_profile from public, anon, authenticated;
grant select on public.portfolio_projects, public.portfolio_profile to anon, authenticated;
drop policy if exists portfolio_read on public.portfolio_projects;
create policy portfolio_read on public.portfolio_projects for select to anon, authenticated using (true);
drop policy if exists portfolio_read on public.portfolio_profile;
create policy portfolio_read on public.portfolio_profile for select to anon, authenticated using (true);

insert into public.portfolio_projects (code, name, description, status) values
('DA1','SVM-IRIS-WEP','Dự đoán loài hoa Iris bằng mô hình SVM.','Đang phát triển'),
('DA2','Breast Cancer SVM Studio','Phân loại mẫu mô vú bằng mô hình SVM trên bộ dữ liệu Wisconsin.','Chưa có liên kết'),
('DA3','','','Chưa cập nhật'),
('DA4','','','Chưa cập nhật')
on conflict (code) do nothing;

insert into public.portfolio_profile (id, bio) values
(1,'Mình dùng trang này để chia sẻ các đồ án học máy, từ bài toán ban đầu đến ứng dụng thực tế.')
on conflict (id) do nothing;

commit;
