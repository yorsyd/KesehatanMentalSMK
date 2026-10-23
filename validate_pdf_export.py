from app import app
from database import get_db_connection


def main():
    app.config.update(TESTING=True, SECRET_KEY='pdf-validation-secret')
    conn = get_db_connection()
    scoped_admin = conn.execute(
        "SELECT id, username, sekolah FROM admin WHERE sekolah IS NOT NULL LIMIT 1"
    ).fetchone()
    student = None
    other_student = None
    if scoped_admin:
        student = conn.execute(
            "SELECT id FROM siswa WHERE sekolah = ? ORDER BY id LIMIT 1",
            (scoped_admin['sekolah'],),
        ).fetchone()
        other_student = conn.execute(
            "SELECT id FROM siswa WHERE sekolah != ? ORDER BY id LIMIT 1",
            (scoped_admin['sekolah'],),
        ).fetchone()
    conn.close()

    if not scoped_admin or not student:
        raise SystemExit('Need a school-scoped admin and matching student in mental_health.db')

    client = app.test_client()
    unauthenticated = client.get(f"/admin/siswa/{student['id']}/pdf")
    assert unauthenticated.status_code == 302
    assert '/admin/login' in unauthenticated.headers['Location']

    with client.session_transaction() as session:
        session['admin_id'] = scoped_admin['id']
        session['admin_username'] = scoped_admin['username']
        session['admin_school'] = scoped_admin['sekolah']

    pdf = client.get(f"/admin/siswa/{student['id']}/pdf")
    assert pdf.status_code == 200
    assert pdf.headers['Content-Type'] == 'application/pdf'
    assert pdf.headers['Content-Disposition'].startswith('attachment;')
    assert pdf.data.startswith(b'%PDF-')
    assert pdf.data

    if other_student:
        cross_school = client.get(f"/admin/siswa/{other_student['id']}/pdf")
        assert cross_school.status_code == 404

    app.config['APPLICATION_ROOT'] = '/mental'
    dashboard = client.get('/admin/dashboard', base_url='http://localhost/mental')
    body = dashboard.get_data(as_text=True)
    assert dashboard.status_code == 200
    assert '/mental/admin/siswa-detail/0' in body
    assert '/mental/admin/siswa/0/pdf' in body

    print('PDF export validation passed')
    print(f"status={pdf.status_code} content_type={pdf.headers['Content-Type']}")
    print(f"signature={pdf.data[:5]!r} bytes={len(pdf.data)}")
    print(f"school_scope_checked={bool(other_student)} prefix_urls_checked=True")


if __name__ == '__main__':
    main()