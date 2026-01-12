from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import emoji

extract = URLExtract()

def fetch_stats(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    # fetch the number of messages
    num_messages = df.shape[0]

    # fetch the total number of words
    words = []
    for message in df['message']:
        words.extend(message.split())

    # fetch number of media messages
    num_media_messages = df[df['message'] == '<Media omitted>\n'].shape[0]

    # fetch number of links shared
    links = []
    for message in df['message']:
        links.extend(extract.find_urls(message))

    return num_messages,len(words),num_media_messages,len(links)

def most_busy_users(df):
    x = df['user'].value_counts().head()
    df = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
        columns={'index': 'name', 'user': 'percent'})
    return x,df

def create_wordcloud(selected_user,df):

    f = open('stop_hinglish.txt', 'r', encoding='utf-8')
    stop_words = f.read()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']

    def remove_stop_words(message):
        y = []
        for word in message.lower().split():
            if word not in stop_words:
                y.append(word)
        return " ".join(y)

    wc = WordCloud(width=500,height=500,min_font_size=10,background_color='white')
    temp['message'] = temp['message'].apply(remove_stop_words)
    df_wc = wc.generate(temp['message'].str.cat(sep=" "))
    return df_wc

def most_common_words(selected_user,df):

    f = open('stop_hinglish.txt', 'r', encoding='utf-8')
    stop_words = f.read()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']

    words = []

    for message in temp['message']:
        for word in message.lower().split():
            if word not in stop_words:
                words.append(word)

    most_common_df = pd.DataFrame(Counter(words).most_common(20))
    return most_common_df

def emoji_helper(selected_user,df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    emojis = []
    for message in df['message']:
        emojis.extend([c for c in message if c in emoji.EMOJI_DATA])

    emoji_df = pd.DataFrame(Counter(emojis).most_common(len(Counter(emojis))))

    return emoji_df

def monthly_timeline(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()

    time = []
    for i in range(timeline.shape[0]):
        time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))

    timeline['time'] = time

    return timeline

def daily_timeline(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    daily_timeline = df.groupby('only_date').count()['message'].reset_index()

    return daily_timeline

def week_activity_map(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['day_name'].value_counts()

def month_activity_map(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['month'].value_counts()

def activity_heatmap(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)

    return user_heatmap

def hourly_activity(selected_user, df):
    """Get message count by hour of the day"""
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    
    # Group by hour and count messages
    hourly_data = df.groupby('hour').size().reset_index(name='message_count')
    
    # Ensure all 24 hours are represented
    all_hours = pd.DataFrame({'hour': range(24)})
    hourly_data = all_hours.merge(hourly_data, on='hour', how='left').fillna(0)
    
    # Add time labels
    def hour_to_label(h):
        if h == 0:
            return '12 AM'
        elif h < 12:
            return f'{h} AM'
        elif h == 12:
            return '12 PM'
        else:
            return f'{h-12} PM'
    
    hourly_data['time_label'] = hourly_data['hour'].apply(hour_to_label)
    
    # Add period of day
    def get_period(h):
        if 5 <= h < 12:
            return 'Morning 🌅'
        elif 12 <= h < 17:
            return 'Afternoon ☀️'
        elif 17 <= h < 21:
            return 'Evening 🌆'
        else:
            return 'Night 🌙'
    
    hourly_data['period'] = hourly_data['hour'].apply(get_period)
    
    return hourly_data

# ============ NEW FEATURES ============

from textblob import TextBlob

def get_sentiment(text):
    """Analyze sentiment of a text and return polarity score (-1 to 1)"""
    try:
        blob = TextBlob(str(text))
        return blob.sentiment.polarity
    except:
        return 0

def get_sentiment_label(score):
    """Convert polarity score to human-readable label"""
    if score > 0.3:
        return 'Positive 😊'
    elif score > 0.1:
        return 'Slightly Positive 🙂'
    elif score > -0.1:
        return 'Neutral 😐'
    elif score > -0.3:
        return 'Slightly Negative 😕'
    else:
        return 'Negative 😢'

def sentiment_analysis(selected_user, df):
    """Perform sentiment analysis on messages"""
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    
    # Filter out media and notifications
    temp = df[df['user'] != 'group_notification'].copy()
    temp = temp[temp['message'] != '<Media omitted>\n']
    
    # Calculate sentiment for each message
    temp['sentiment'] = temp['message'].apply(get_sentiment)
    temp['sentiment_label'] = temp['sentiment'].apply(get_sentiment_label)
    
    return temp

def mood_timeline(selected_user, df):
    """Create mood timeline data grouped by date"""
    sentiment_df = sentiment_analysis(selected_user, df)
    
    # Group by date and calculate average sentiment
    mood_data = sentiment_df.groupby('only_date').agg({
        'sentiment': 'mean',
        'message': 'count'
    }).reset_index()
    
    mood_data.columns = ['date', 'avg_sentiment', 'message_count']
    mood_data['mood'] = mood_data['avg_sentiment'].apply(get_sentiment_label)
    
    return mood_data

def get_chat_summary(selected_user, df, num_messages=50):
    """Generate a summary of the chat"""
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    
    # Filter out media and notifications
    temp = df[df['user'] != 'group_notification'].copy()
    temp = temp[temp['message'] != '<Media omitted>\n']
    
    # Get recent messages for summary
    recent = temp.tail(num_messages)
    
    # Basic statistics
    total_messages = len(temp)
    unique_users = temp['user'].nunique()
    
    # Time range
    date_range = f"{temp['date'].min().strftime('%d %b %Y')} to {temp['date'].max().strftime('%d %b %Y')}"
    
    # Most active user
    most_active = temp['user'].value_counts().head(1)
    most_active_user = most_active.index[0] if len(most_active) > 0 else "N/A"
    most_active_count = most_active.values[0] if len(most_active) > 0 else 0
    
    # Average sentiment
    avg_sentiment = temp['message'].apply(get_sentiment).mean()
    overall_mood = get_sentiment_label(avg_sentiment)
    
    # Most common topics (simple word frequency)
    all_words = ' '.join(temp['message'].tolist()).lower().split()
    # Filter out common stop words
    stop_words = ['i', 'me', 'my', 'you', 'your', 'we', 'our', 'the', 'a', 'an', 'is', 'are', 'was', 'were', 
                  'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from', 'it', 'this', 'that', 'and', 
                  'or', 'but', 'if', 'so', 'as', 'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                  'would', 'could', 'should', 'may', 'might', 'can', 'not', 'no', 'yes', 'ok', 'okay',
                  'hi', 'hello', 'hey', 'bye', 'thanks', 'thank', 'please', 'bhai', 'bro', 'yaar', 'haan',
                  'nahi', 'kya', 'hai', 'ho', 'tha', 'thi', 'kar', 'ke', 'se', 'ko', 'ka', 'ki', 'ne', 'me']
    
    filtered_words = [w for w in all_words if len(w) > 2 and w not in stop_words]
    word_counts = Counter(filtered_words)
    top_topics = word_counts.most_common(5)
    
    summary = {
        'total_messages': total_messages,
        'unique_users': unique_users,
        'date_range': date_range,
        'most_active_user': most_active_user,
        'most_active_count': most_active_count,
        'overall_mood': overall_mood,
        'avg_sentiment': round(avg_sentiment, 3),
        'top_topics': top_topics
    }
    
    return summary

def user_sentiment_comparison(df):
    """Compare sentiment across all users"""
    temp = df[df['user'] != 'group_notification'].copy()
    temp = temp[temp['message'] != '<Media omitted>\n']
    
    temp['sentiment'] = temp['message'].apply(get_sentiment)
    
    user_sentiments = temp.groupby('user')['sentiment'].agg(['mean', 'count']).reset_index()
    user_sentiments.columns = ['user', 'avg_sentiment', 'message_count']
    user_sentiments = user_sentiments.sort_values('avg_sentiment', ascending=False)
    
    return user_sentiments











