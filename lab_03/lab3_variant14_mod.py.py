def categorize_access_events(events_list):
    result = {}
    for user, zone, status in events_list:
        if zone not in result:
            result[zone] = []
        result[zone].append((user, zone, status))
    return result


def get_blocked_users(events_list):
    return {user for user, zone, status in events_list if status == 'DENIED'}


def get_last_access_logs(events_list, n=3):
    return events_list[-n:]


if __name__ == '__main__':
    test_events = [
        ('Ivanov', 'ServerRoom', 'ALLOWED'),
        ('Petrov', 'Lab-1', 'DENIED'),
        ('Sidorov', 'ServerRoom', 'DENIED'),
        ('Ivanov', 'Lab-1', 'ALLOWED')
    ]
    print('=== АВТОТЕСТ МОДУЛЯ ===')
    print('Группировка по зонам:', categorize_access_events(test_events))
    print('Нарушители:', get_blocked_users(test_events))
    print('Последние 3 записи:', get_last_access_logs(test_events, 3))
