import grpc
from generated.proto import email_service_pb2, email_service_pb2_grpc
from .email_templates import get_template
from .database import Session
from .models import EmailLog
from .email_sender import send_email
from datetime import datetime
from sqlalchemy import func


class EmailService(email_service_pb2_grpc.EmailServiceServicer):
    def SendEmail(self, request, context):
        try:
            template = get_template(request.template_name)

            if not template:
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details(f"Template '{request.template_name}' not found")
                return email_service_pb2.SendEmailResponse()

            if not template.validate_data(dict(request.template_data)):
                missing_params = [param for param in template.required_params
                                  if param not in request.template_data]
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details(f"Missing required parameters: {missing_params}")
                return email_service_pb2.SendEmailResponse()

            results = []
            for email in request.recipient_emails:
                success, error_message = self._send_single_email(
                    template, email, dict(request.template_data)
                )
                results.append(email_service_pb2.EmailResult(
                    email=email,
                    success=success,
                    error_message=error_message or ""
                ))

            return email_service_pb2.SendEmailResponse(results=results)

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return email_service_pb2.SendEmailResponse()

    def GetEmailStats(self, request, context):
        try:
            with Session() as session:
                total = session.query(EmailLog).filter(
                    EmailLog.recipient_email == request.email
                ).count()

                template_stats = session.query(
                    EmailLog.template_name,
                    func.count(EmailLog.id)
                ).filter(
                    EmailLog.recipient_email == request.email
                ).group_by(EmailLog.template_name).all()

                stats_dict = {name: count for name, count in template_stats}

                return email_service_pb2.EmailStatsResponse(
                    email=request.email,
                    total_emails=total,
                    template_stats=stats_dict
                )

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return email_service_pb2.EmailStatsResponse()

    def _send_single_email(self, template, email, data):
        try:
            if not template.validate_data(data):
                return False, "Missing required template parameters"

            message_hash = template.generate_hash(email, data)

            # Проверка на дубликат
            with Session() as session:
                existing = session.query(EmailLog).filter(
                    EmailLog.message_hash == message_hash
                ).first()

                if existing:
                    return False, "Duplicate email detected"

            # Отправка email
            subject = template.render_subject(data)
            body = template.render_body(data)

            success = send_email(email, subject, body)

            # Логирование
            with Session() as session:
                log = EmailLog(
                    template_name=template.name,
                    recipient_email=email,
                    subject=subject,
                    body=body,
                    success=success,
                    message_hash=message_hash,
                    sent_at=datetime.utcnow()
                )
                session.add(log)
                session.commit()

            return success, "" if success else "Failed to send email"

        except Exception as e:
            return False, str(e)