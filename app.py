import csv
import io
import os
import sqlite3
from datetime import date, datetime

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "spa.db")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "suali-spa-dev-key")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def column_exists(db, table_name, column_name):
    rows = db.execute(f"PRAGMA table_info({table_name})").fetchall()
    return any(row["name"] == column_name for row in rows)


def init_db():
    db = get_db()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            birth_date TEXT,
            allergies TEXT,
            pregnancy TEXT,
            surgeries TEXT,
            hypertension TEXT,
            consent INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS session_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            note TEXT NOT NULL,
            treatment TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            service TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'programada',
            payment_amount REAL NOT NULL DEFAULT 0,
            payment_status TEXT NOT NULL DEFAULT 'pendiente',
            payment_method TEXT,
            notes TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE CASCADE
        );
        """
    )

    # Migración simple para bases ya existentes.
    if not column_exists(db, "clients", "consent"):
        db.execute("ALTER TABLE clients ADD COLUMN consent INTEGER NOT NULL DEFAULT 0")

    db.commit()


@app.before_request
def before_request():
    init_db()


def has_medical_alert(client):
    fields = [
        (client["allergies"] or "").strip(),
        (client["pregnancy"] or "").strip(),
        (client["surgeries"] or "").strip(),
        (client["hypertension"] or "").strip(),
    ]
    return any(fields)


def parse_money(value):
    if value is None:
        return 0.0
    cleaned = str(value).strip().replace(",", "")
    if cleaned == "":
        return 0.0
    return float(cleaned)


@app.route("/")
def dashboard():
    query = request.args.get("q", "").strip()
    today = date.today().isoformat()

    db = get_db()
    today_appointments = db.execute(
        """
        SELECT a.*, c.full_name, c.phone
        FROM appointments a
        JOIN clients c ON c.id = a.client_id
        WHERE a.appointment_date = ?
        ORDER BY a.appointment_time ASC
        """,
        (today,),
    ).fetchall()

    clients = []
    if query:
        like = f"%{query}%"
        clients = db.execute(
            """
            SELECT *
            FROM clients
            WHERE full_name LIKE ? OR phone LIKE ?
            ORDER BY full_name ASC
            LIMIT 20
            """,
            (like, like),
        ).fetchall()

    return render_template(
        "dashboard.html",
        today=today,
        today_appointments=today_appointments,
        query=query,
        clients=clients,
        has_medical_alert=has_medical_alert,
    )


@app.route("/clients/new", methods=["GET", "POST"])
def new_client():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        birth_date = request.form.get("birth_date", "").strip()
        allergies = request.form.get("allergies", "").strip()
        pregnancy = request.form.get("pregnancy", "").strip()
        surgeries = request.form.get("surgeries", "").strip()
        hypertension = request.form.get("hypertension", "").strip()
        consent = 1 if request.form.get("consent") else 0

        if not full_name or not phone:
            flash("Nombre y teléfono son obligatorios.", "error")
            return render_template("new_client.html", form=request.form)

        if not consent:
            flash("Debes capturar la casilla de consentimiento informado.", "error")
            return render_template("new_client.html", form=request.form)

        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO clients (
                full_name, phone, email, birth_date,
                allergies, pregnancy, surgeries, hypertension,
                consent, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                full_name,
                phone,
                email,
                birth_date,
                allergies,
                pregnancy,
                surgeries,
                hypertension,
                consent,
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        db.commit()
        flash("Cliente registrado correctamente.", "success")
        return redirect(url_for("client_profile", client_id=cursor.lastrowid))

    return render_template("new_client.html", form={})


@app.route("/clients/<int:client_id>", methods=["GET", "POST"])
def client_profile(client_id):
    db = get_db()
    client = db.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
    if client is None:
        flash("Cliente no encontrado.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        note = request.form.get("note", "").strip()
        treatment = request.form.get("treatment", "").strip()
        if not note:
            flash("La nota de sesión no puede estar vacía.", "error")
        else:
            db.execute(
                """
                INSERT INTO session_notes (client_id, note, treatment, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (client_id, note, treatment, datetime.now().isoformat(timespec="seconds")),
            )
            db.commit()
            flash("Nota de sesión guardada.", "success")
        return redirect(url_for("client_profile", client_id=client_id))

    notes = db.execute(
        """
        SELECT * FROM session_notes
        WHERE client_id = ?
        ORDER BY id DESC
        """,
        (client_id,),
    ).fetchall()
    appointments = db.execute(
        """
        SELECT * FROM appointments
        WHERE client_id = ?
        ORDER BY appointment_date DESC, appointment_time DESC
        """,
        (client_id,),
    ).fetchall()

    return render_template(
        "client_profile.html",
        client=client,
        notes=notes,
        appointments=appointments,
        has_medical_alert=has_medical_alert,
    )


@app.route("/appointments/new", methods=["GET", "POST"])
def new_appointment():
    db = get_db()
    clients = db.execute("SELECT id, full_name, phone FROM clients ORDER BY full_name ASC").fetchall()

    if request.method == "POST":
        client_id = request.form.get("client_id", "").strip()
        appointment_date = request.form.get("appointment_date", "").strip()
        appointment_time = request.form.get("appointment_time", "").strip()
        service = request.form.get("service", "").strip()
        status = request.form.get("status", "programada").strip()
        payment_amount = request.form.get("payment_amount", "0").strip()
        payment_status = request.form.get("payment_status", "pendiente").strip()
        payment_method = request.form.get("payment_method", "").strip()
        notes = request.form.get("notes", "").strip()

        if not client_id or not appointment_date or not appointment_time or not service:
            flash("Cliente, fecha, hora y servicio son obligatorios.", "error")
            return render_template("new_appointment.html", clients=clients, form=request.form)

        try:
            amount_value = parse_money(payment_amount)
        except ValueError:
            flash("El monto del pago no es válido.", "error")
            return render_template("new_appointment.html", clients=clients, form=request.form)

        db.execute(
            """
            INSERT INTO appointments (
                client_id, appointment_date, appointment_time, service,
                status, payment_amount, payment_status, payment_method, notes, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(client_id),
                appointment_date,
                appointment_time,
                service,
                status,
                amount_value,
                payment_status,
                payment_method,
                notes,
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        db.commit()
        flash("Cita agendada correctamente.", "success")
        return redirect(url_for("dashboard"))

    return render_template("new_appointment.html", clients=clients, form={"appointment_date": date.today().isoformat()})


@app.route("/appointments/<int:appointment_id>/payment", methods=["POST"])
def update_payment(appointment_id):
    db = get_db()
    appointment = db.execute("SELECT * FROM appointments WHERE id = ?", (appointment_id,)).fetchone()
    if appointment is None:
        flash("Cita no encontrada.", "error")
        return redirect(url_for("dashboard"))

    payment_status = request.form.get("payment_status", "pendiente").strip()
    payment_method = request.form.get("payment_method", "").strip()
    payment_amount = request.form.get("payment_amount", "0").strip()

    try:
        amount_value = parse_money(payment_amount)
    except ValueError:
        flash("El monto del pago no es válido.", "error")
        return redirect(url_for("dashboard"))

    db.execute(
        """
        UPDATE appointments
        SET payment_status = ?, payment_method = ?, payment_amount = ?
        WHERE id = ?
        """,
        (payment_status, payment_method, amount_value, appointment_id),
    )
    db.commit()
    flash("Pago actualizado correctamente.", "success")
    return redirect(url_for("dashboard"))


@app.route("/export/csv")
def export_csv():
    db = get_db()
    clients = db.execute("SELECT * FROM clients ORDER BY id ASC").fetchall()
    notes = db.execute(
        """
        SELECT sn.*, c.full_name AS client_name
        FROM session_notes sn
        JOIN clients c ON c.id = sn.client_id
        ORDER BY sn.id ASC
        """
    ).fetchall()
    appointments = db.execute(
        """
        SELECT a.*, c.full_name AS client_name, c.phone AS client_phone
        FROM appointments a
        JOIN clients c ON c.id = a.client_id
        ORDER BY a.id ASC
        """
    ).fetchall()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["=== CLIENTES ==="])
    writer.writerow(
        [
            "id",
            "full_name",
            "phone",
            "email",
            "birth_date",
            "allergies",
            "pregnancy",
            "surgeries",
            "hypertension",
            "consent",
            "created_at",
        ]
    )
    for c in clients:
        writer.writerow(
            [
                c["id"],
                c["full_name"],
                c["phone"],
                c["email"] or "",
                c["birth_date"] or "",
                c["allergies"] or "",
                c["pregnancy"] or "",
                c["surgeries"] or "",
                c["hypertension"] or "",
                "si" if c["consent"] else "no",
                c["created_at"],
            ]
        )

    writer.writerow([])
    writer.writerow(["=== NOTAS DE SESION ==="])
    writer.writerow(["id", "client_id", "client_name", "treatment", "note", "created_at"])
    for n in notes:
        writer.writerow([n["id"], n["client_id"], n["client_name"], n["treatment"] or "", n["note"], n["created_at"]])

    writer.writerow([])
    writer.writerow(["=== CITAS ==="])
    writer.writerow(
        [
            "id",
            "client_id",
            "client_name",
            "client_phone",
            "appointment_date",
            "appointment_time",
            "service",
            "status",
            "payment_amount",
            "payment_status",
            "payment_method",
            "notes",
            "created_at",
        ]
    )
    for a in appointments:
        writer.writerow(
            [
                a["id"],
                a["client_id"],
                a["client_name"],
                a["client_phone"],
                a["appointment_date"],
                a["appointment_time"],
                a["service"],
                a["status"],
                f"{a['payment_amount']:.2f}",
                a["payment_status"],
                a["payment_method"] or "",
                a["notes"] or "",
                a["created_at"],
            ]
        )

    output.seek(0)
    filename = f"respaldo_spa_{date.today().isoformat()}.csv"
    return send_file(
        io.BytesIO(output.getvalue().encode("utf-8-sig")),
        mimetype="text/csv",
        as_attachment=True,
        download_name=filename,
    )


if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
