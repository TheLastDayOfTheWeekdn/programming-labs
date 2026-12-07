import sys
from lab3_variant14_mod import categorize_access_events, get_blocked_users, get_last_access_logs


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3

    events = [
        ('Ivanov', 'ServerRoom', 'ALLOWED'),
        ('Petrov', 'Lab-1', 'DENIED'),
        ('Sidorov', 'ServerRoom', 'DENIED'),
        ('Ivanov', 'Lab-1', 'ALLOWED')
    ]

    zones = categorize_access_events(events)
    blocked = get_blocked_users(events)
    recent = get_last_access_logs(events, n)

    print('=== СКУД УМНОГО ЗДАНИЯ (BMS) ===')
    print(f'Запрашиваемое число свежих логов (sys.argv): {n}')
    print(f'Всего событий в журнале: {len(events)}')
    print()
    print('Группировка событий по зонам:')
    for zone, records in zones.items():
        print(f'  {zone}: {len(records)} проходов')
    print()
    print(f'Нарушители доступа (set): {blocked}')
    print(f'Свежие проходы (срез[-{n}:]): {recent}')


if __name__ == '__main__':
    main()
