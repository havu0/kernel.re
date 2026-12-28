# Blog view counter

Every post detail page records one page view when its JavaScript loads. KR and
EN send the same post ID, and reloading or switching languages counts as a
new page view. The counter stores only post IDs and totals in SQLite. It starts
at zero and does not import historical visits.

Deploy the generated Astro site to `/var/www/html` as usual. It includes
`post-view-ids.json`, which lists the published posts the API accepts. The
counter stays hidden if the API is unavailable.

On the nginx host, install the backend and service once. The host needs
Python 3 with SQLite 3.35 or later.

```sh
sudo install -D -m 644 deploy/post_views.py /opt/kernel-post-views/post_views.py
sudo install -m 644 deploy/kernel-post-views.service /etc/systemd/system/kernel-post-views.service
sudo install -m 644 deploy/post-views.nginx.conf /etc/nginx/snippets/kernel-post-views.conf
sudo systemctl daemon-reload
sudo systemctl enable --now kernel-post-views.service
```

Add `include snippets/kernel-post-views.conf;` inside the nginx `server`
block that serves kernel.re. Validate with `sudo nginx -t` and reload with
`sudo systemctl reload nginx`. Keep the API uncached at any proxy in front
of nginx. The database is kept in `/var/lib/kernel-post-views`, outside the
web root. Back it up to preserve view counts across host migrations.
