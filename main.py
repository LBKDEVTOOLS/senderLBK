from flask import Flask, render_template, request
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import requests
import os

app = Flask(__name__)


def send_email_smtp(
    smtp_host,
    smtp_port,
    smtp_user,
    smtp_password,
    from_name,
    from_email,
    subject,
    html_body,
    recipients,
    use_tls=True,
):
    results = []
    try:
        server = smtplib.SMTP(smtp_host, int(smtp_port), timeout=30)
        server.ehlo()

        if use_tls:
            server.starttls()
            server.ehlo()

        if smtp_user and smtp_password:
            server.login(smtp_user, smtp_password)

        for r in recipients:
            email = r.strip()
            if not email:
                continue

            msg = MIMEMultipart("alternative")
            msg["From"] = f"{from_name} <{from_email}>" if from_name else from_email
            msg["To"] = email
            msg["Subject"] = subject

            part_html = MIMEText(html_body, "html", "utf-8")
            msg.attach(part_html)

            try:
                server.sendmail(from_email, [email], msg.as_string())
                results.append((email, True, "OK"))
            except Exception as e:
                results.append((email, False, str(e)))

        server.quit()
    except Exception as e:
        results.append(("GLOBAL", False, str(e)))

    return results


def send_email_api(
    provider,
    api_key,
    from_name,
    from_email,
    subject,
    html_body,
    recipients,
    domain=None,
):
    results = []

    if not api_key:
        return [("GLOBAL", False, "Clé API manquante.")]

    try:
        if provider == "sendgrid":
            url = "https://api.sendgrid.com/v3/mail/send"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }

            for r in recipients:
                email = r.strip()
                if not email:
                    continue

                data = {
                    "personalizations": [{"to": [{"email": email}]}],
                    "from": {
                        "email": from_email,
                        **({"name": from_name} if from_name else {}),
                    },
                    "subject": subject,
                    "content": [
                        {
                            "type": "text/html",
                            "value": html_body,
                        }
                    ],
                }

                try:
                    resp = requests.post(url, headers=headers, json=data, timeout=30)
                    if resp.status_code in (200, 202):
                        results.append((email, True, "OK"))
                    else:
                        results.append(
                            (
                                email,
                                False,
                                f"Code {resp.status_code}: {resp.text[:200]}",
                            )
                        )
                except Exception as e:
                    results.append((email, False, str(e)))

        elif provider == "mailgun":
            if not domain:
                return [("GLOBAL", False, "Domaine Mailgun manquant.")]

            url = f"https://api.mailgun.net/v3/{domain}/messages"
            auth = ("api", api_key)

            for r in recipients:
                email = r.strip()
                if not email:
                    continue

                data = {
                    "from": f"{from_name} <{from_email}>" if from_name else from_email,
                    "to": email,
                    "subject": subject,
                    "html": html_body,
                }

                try:
                    resp = requests.post(url, auth=auth, data=data, timeout=30)
                    if resp.status_code in (200, 202):
                        results.append((email, True, "OK"))
                    else:
                        results.append(
                            (
                                email,
                                False,
                                f"Code {resp.status_code}: {resp.text[:200]}",
                            )
                        )
                except Exception as e:
                    results.append((email, False, str(e)))
        else:
            results.append(
                ("GLOBAL", False, "Fournisseur API non supporté (sendgrid ou mailgun).")
            )

    except Exception as e:
        results.append(("GLOBAL", False, str(e)))

    return results


def send_email_custom_api(
    api_url,
    api_token,
    from_name,
    from_email,
    subject,
    html_body,
    recipients,
):
    """
    Envoie les emails via une URL API personnalisée.
    Format JSON envoyé à ton endpoint :

    {
      "token": "VOTRE_TOKEN_ICI",
      "from_name": "...",
      "from_email": "...",
      "subject": "...",
      "html": "...",
      "recipient": "email@exemple.com"
    }

    Ton serveur doit renvoyer un code 2xx (200/201/202) si OK.
    """
    results = []

    if not api_url:
        return [("GLOBAL", False, "URL API personnalisée manquante.")]

    for r in recipients:
        email = r.strip()
        if not email:
            continue

        payload = {
            "token": api_token or "",
            "from_name": from_name,
            "from_email": from_email,
            "subject": subject,
            "html": html_body,
            "recipient": email,
        }

        try:
            resp = requests.post(api_url, json=payload, timeout=30)
            if 200 <= resp.status_code < 300:
                results.append((email, True, "OK"))
            else:
                results.append(
                    (
                        email,
                        False,
                        f"Code {resp.status_code}: {resp.text[:200]}",
                    )
                )
        except Exception as e:
            results.append((email, False, str(e)))

    return results


@app.route("/", methods=["GET", "POST"])
def index():
    from_name = ""
    from_email = ""
    subject = ""
    html_body = ""
    recipients_raw = ""
    smtp_host = ""
    smtp_port = "587"
    smtp_user = ""
    use_tls = True
    send_method = "smtp"
    api_provider = "sendgrid"
    api_key = ""
    api_domain = ""
    custom_api_url = ""
    custom_api_token = ""
    results = None
    error = None

    if request.method == "POST":
        from_name = request.form.get("from_name", "").strip()
        from_email = request.form.get("from_email", "").strip()
        subject = request.form.get("subject", "").strip()
        html_body = request.form.get("html_body", "")
        recipients_raw = request.form.get("recipients", "")

        smtp_host = request.form.get("smtp_host", "").strip()
        smtp_port = request.form.get("smtp_port", "587").strip()
        smtp_user = request.form.get("smtp_user", "").strip()
        smtp_password = request.form.get("smtp_password", "").strip()
        use_tls = request.form.get("use_tls") == "on"

        send_method = request.form.get("send_method", "smtp")
        api_provider = request.form.get("api_provider", "sendgrid")
        api_key = request.form.get("api_key", "").strip()
        api_domain = request.form.get("api_domain", "").strip()

        custom_api_url = request.form.get("custom_api_url", "").strip()
        custom_api_token = request.form.get("custom_api_token", "").strip()

        recipients = [line.strip() for line in recipients_raw.splitlines() if line.strip()]

        if not (from_email and subject and html_body and recipients):
            error = "Merci de remplir au minimum : email d’expéditeur, objet, contenu HTML et au moins un destinataire."
        else:
            if send_method == "smtp":
                if not smtp_host:
                    error = "Pour SMTP : l’hôte SMTP est obligatoire."
                else:
                    results = send_email_smtp(
                        smtp_host=smtp_host,
                        smtp_port=smtp_port,
                        smtp_user=smtp_user,
                        smtp_password=smtp_password,
                        from_name=from_name,
                        from_email=from_email,
                        subject=subject,
                        html_body=html_body,
                        recipients=recipients,
                        use_tls=use_tls,
                    )
            elif send_method == "api":
                if not api_key:
                    error = "Pour l’API (SendGrid / Mailgun) : la clé API est obligatoire."
                else:
                    results = send_email_api(
                        provider=api_provider,
                        api_key=api_key,
                        from_name=from_name,
                        from_email=from_email,
                        subject=subject,
                        html_body=html_body,
                        recipients=recipients,
                        domain=api_domain,
                    )
            elif send_method == "custom":
                if not custom_api_url:
                    error = "Pour la Custom API : l’URL de l’API est obligatoire."
                else:
                    results = send_email_custom_api(
                        api_url=custom_api_url,
                        api_token=custom_api_token,
                        from_name=from_name,
                        from_email=from_email,
                        subject=subject,
                        html_body=html_body,
                        recipients=recipients,
                    )
            else:
                error = "Méthode d’envoi inconnue."

    return render_template(
        "index.html",
        error=error,
        results=results,
        from_name=from_name,
        from_email=from_email,
        subject=subject,
        html_body=html_body,
        recipients=recipients_raw,
        smtp_host=smtp_host,
        smtp_port=smtp_port,
        smtp_user=smtp_user,
        use_tls=use_tls,
        send_method=send_method,
        api_provider=api_provider,
        api_key=api_key,
        api_domain=api_domain,
        custom_api_url=custom_api_url,
        custom_api_token=custom_api_token,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=True)

