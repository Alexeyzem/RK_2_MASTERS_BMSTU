import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime


def process_and_plot_base(tickets_data):
    """
       Processes data and builds the necessary visualizations

       @param tickets_data: dataframe containing ticket data from json like
        [
            {
                "assigned_staff_id": 14,
                "category_id": 4,
                "category_name": "Технический сбой",
                "closed_at": "Wed, 12 Nov 2025 22:17:19 GMT",
                "comments_count": 2,
                "created_at": "Sat, 18 Oct 2025 22:17:19 GMT",
                "description": "В системе наблюдается ошибка при выполнении операции. Пользователь предоставил подробное описание шагов воспроизведения.",
                "status_id": 3,
                "status_name": "Ожидает ответа пользователя",
                "subject": "Сбой в работе базы данных - 37",
                "ticket_id": 37,
                "updated_at": "Mon, 03 Nov 2025 22:17:19 GMT",
                "user_id": 127,
                "user_name": "Орлова Анна Дмитриевна"
            },
        ]
    """

    if not tickets_data:
        print("Нет данных для отображения.")
        return

    df = pd.DataFrame(tickets_data)

    date_format = "%a, %d %b %Y %H:%M:%S GMT"

    df['created_at'] = pd.to_datetime(df['created_at'], format=date_format, errors='coerce')
    df['closed_at'] = pd.to_datetime(df['closed_at'], format=date_format, errors='coerce')

    df['created_date'] = df['created_at'].dt.date
    df['created_hour'] = df['created_at'].dt.hour
    df['day_of_week'] = df['created_at'].dt.day_name()
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    df['resolution_time_hours'] = (df['closed_at'] - df['created_at']).dt.total_seconds() / 3600

    fig = plt.figure(figsize=(18, 12))
    gs = fig.add_gridspec(3, 2)

    # 1. Линейный график: Динамика создания по дням
    ax1 = fig.add_subplot(gs[0, 0])
    daily_counts = df.groupby('created_date').size()
    daily_counts.plot(kind='line', marker='o', ax=ax1, color='b')
    ax1.set_title('Динамика создания тикетов по дням')
    ax1.set_xlabel('Дата')
    ax1.set_ylabel('Количество')
    ax1.grid(True, linestyle='--')

    # 2. Круговая диаграмма: Распределение по категориям
    ax2 = fig.add_subplot(gs[0, 1])
    cat_counts = df['category_name'].value_counts()
    ax2.pie(cat_counts, labels=cat_counts.index, autopct='%1.1f%%', startangle=140)
    ax2.set_title('Распределение тикетов по категориям')

    # 3. Столбчатая диаграмма: Распределение по часам суток
    ax3 = fig.add_subplot(gs[1, 0])
    hour_counts = df['created_hour'].value_counts().sort_index()
    # Заполняем пропущенные часы нулями
    hour_counts = hour_counts.reindex(range(24), fill_value=0)
    sns.barplot(x=hour_counts.index, y=hour_counts.values, ax=ax3, palette="viridis")
    ax3.set_title('Активность создания тикетов по часам')
    ax3.set_xlabel('Час дня (0-23)')
    ax3.set_ylabel('Количество')

    # 4. Горизонтальная диаграмма: Среднее время решения по категориям
    ax4 = fig.add_subplot(gs[1, 1])
    avg_res_time = df.groupby('category_name')['resolution_time_hours'].mean().sort_values()
    sns.barplot(x=avg_res_time.values, y=avg_res_time.index, ax=ax4, orient='h', palette="magma")
    ax4.set_title('Среднее время решения (в часах)')
    ax4.set_xlabel('Часы')

    # 5. Тепловая карта: Дни недели vs Часы
    ax5 = fig.add_subplot(gs[2, :])
    heatmap_data = df.pivot_table(index='day_of_week', columns='created_hour', values='ticket_id', aggfunc='count',
                                  fill_value=0)
    # Реиндексируем, чтобы дни шли по порядку, а часы от 0 до 23
    heatmap_data = heatmap_data.reindex(days_order, axis=0).reindex(range(24), axis=1, fill_value=0)

    sns.heatmap(heatmap_data, cmap="YlGnBu", annot=True, fmt='g', ax=ax5)
    ax5.set_title('Тепловая карта активности (День недели / Час)')
    ax5.set_ylabel('')
    ax5.set_xlabel('Час дня')

    plt.tight_layout()
    plt.show()

    # Таблица: Топ-5 проблемных категорий
    print("\nТоп-5 самых проблемных категорий")
    top_categories = df['category_name'].value_counts().head(5).reset_index()
    top_categories.columns = ['Категория', 'Количество тикетов']
    print(top_categories.to_string(index=False))


def plot_staff_activity(staff_data):
    """
           Processes data and builds the necessary visualizations

           @param staff_data: dataframe containing staff data from json like
            [
                {
                    "active_tickets": 8,
                    "assigned_tickets": 13,
                    "department": "Отдел сетевой инфраструктуры",
                    "email": "support12@company.com",
                    "full_name": "Кириллов Антон Васильевич",
                    "is_active": true,
                    "resolved_tickets": 5,
                    "staff_id": 12,
                    "username": "support12"
                }
            ]
    """

    if not staff_data:
        print("Нет данных о сотрудниках для отображения.")
        return

    df = pd.DataFrame(staff_data)

    # Устанавливаем 'full_name' как индекс, чтобы Pandas использовал имена как подписи оси X
    df.set_index('full_name', inplace=True)

    # Оставляем только нужные колонки для графика
    columns_to_plot = ['assigned_tickets', 'active_tickets', 'resolved_tickets']
    df_plot = df[columns_to_plot]

    # Переименуем колонки
    df_plot.columns = ['Назначено', 'Активно', 'Решено']

    ax = df_plot.plot(kind='bar', figsize=(12, 6), width=0.8, color=['#1f77b4', '#ff7f0e', '#2ca02c'])

    plt.title('Активность сотрудников отдела', fontsize=16)
    plt.xlabel('Сотрудник', fontsize=12)
    plt.ylabel('Количество тикетов', fontsize=12)

    # Поворачиваем имена сотрудников на 45 градусов, чтобы они не накладывались друг на друга
    plt.xticks(rotation=45, ha='right')

    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()

    plt.show()
