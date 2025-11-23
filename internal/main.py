import json
import requests

from process import process_and_plot_base, plot_staff_activity

BASE_URL = "http://193.233.171.205:5000"

DEFAULT_USER = {
    "login": "analyst_ni",
    "code": "EfG45pQr67Mn",
}


def make_request_with_auth(endpoint, login, code):
    """
    Performs an authenticated GET request to the specified API endpoint.

    @param endpoint: API endpoint (e.g., '/api/v1/ticket')
    @param login: Username for authentication
    @param code: Password for authentication
    @return: JSON response from the API or None if request failed
    """

    url = f"{BASE_URL}{endpoint}"
    params = {'login': login, 'code': code}

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error making request: {e}")
        return None
    except json.JSONDecodeError:
        print("Error: Invalid JSON response.")
        return None


def main():
    tickets_res = make_request_with_auth("/api/v1/tickets", DEFAULT_USER.get("login"), DEFAULT_USER.get("code"))

    if tickets_res:
        process_and_plot_base(tickets_res)
    else:
        print("Не удалось получить данные о тикетах")

    staff_res = make_request_with_auth("/api/v1/staff", DEFAULT_USER.get("login"), DEFAULT_USER.get("code"))
    if staff_res:
        plot_staff_activity(staff_res)
    else:
        print("Не удалось получить данные о сотрудниках")


if __name__ == "__main__":
    main()
