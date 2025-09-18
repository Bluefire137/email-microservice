import grpc
import sys
import os
import argparse

sys.path.append(os.path.join(os.path.dirname(__file__), '../generated'))

from generated.proto import email_service_pb2
from generated.proto import email_service_pb2_grpc


class EmailClient:
    def __init__(self, host='localhost', port=50051):
        self.channel = grpc.insecure_channel(f'{host}:{port}')
        self.stub = email_service_pb2_grpc.EmailServiceStub(self.channel)

    def send_email(self, template_name, recipient_emails, template_data):
        request = email_service_pb2.SendEmailRequest(
            template_name=template_name,
            recipient_emails=recipient_emails,
            template_data=template_data
        )
        return self.stub.SendEmail(request)

    def get_stats(self, email):
        request = email_service_pb2.EmailStatsRequest(email=email)
        return self.stub.GetEmailStats(request)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='localhost', help='Server host')
    parser.add_argument('--port', default=50051, type=int, help='Server port')
    args = parser.parse_args()

    client = EmailClient(host=args.host, port=args.port)

    print("1. Testing welcome template to multiple emails...")
    response = client.send_email(
        template_name="welcome",
        recipient_emails=["user1@example.com", "user2@example.com", "user3@example.com"],
        template_data={"user_name": "Алексей", "company_name": "NetAngels"}
    )

    print("Send results for welcome template:")
    for result in response.results:
        status = "✓" if result.success else "✗"
        print(f"  {status} {result.email}: {result.error_message or 'Success'}")

    print("\n2. Testing notification template to multiple emails...")
    response2 = client.send_email(
        template_name="notification",
        recipient_emails=["admin@example.com", "manager@example.com", "user1@example.com"],
        template_data={
            "subject": "Важное уведомление",
            "message": "Завтра scheduled maintenance с 2:00 до 4:00",
            "action_url": "https://dashboard.example.com"
        }
    )

    print("Send results for notification template:")
    for result in response2.results:
        status = "✓" if result.success else "✗"
        print(f"  {status} {result.email}: {result.error_message or 'Success'}")

    print("\n3. Testing email statistics for different users...")

    # Статистика для user1@example.com (получал оба типа писем)
    stats1 = client.get_stats("user1@example.com")
    print(f"Stats for user1@example.com:")
    print(f"  Total emails: {stats1.total_emails}")
    print(f"  By template: {dict(stats1.template_stats)}")

    # Статистика для admin@example.com (только notification)
    stats2 = client.get_stats("admin@example.com")
    print(f"\nStats for admin@example.com:")
    print(f"  Total emails: {stats2.total_emails}")
    print(f"  By template: {dict(stats2.template_stats)}")

    # Статистика для non-existent user
    stats3 = client.get_stats("nonexistent@example.com")
    print(f"\nStats for nonexistent@example.com:")
    print(f"  Total emails: {stats3.total_emails}")
    print(f"  By template: {dict(stats3.template_stats)}")

    print("\n4. Testing error cases...")

    try:
        # Несуществующий шаблон
        error_response = client.send_email(
            template_name="nonexistent",
            recipient_emails=["test@example.com"],
            template_data={}
        )
        print("Non-existent template test passed")
    except grpc._channel._InactiveRpcError as e:
        print(f"✓ Non-existent template correctly rejected: {e.details()}")

    try:
        # Недостающие параметры для welcome
        error_response = client.send_email(
            template_name="welcome",
            recipient_emails=["test@example.com"],
            template_data={"user_name": "Алексей"}  # специально пропущен company_name
        )
        print("Missing params test passed")
    except grpc._channel._InactiveRpcError as e:
        print(f"✓ Missing parameters correctly rejected: {e.details()}")

    print("\nAll tests completed!")