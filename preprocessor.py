import re
import pandas as pd

def preprocess(data):
    # Normalize unicode spaces (common in some Whatsapp exports)
    data = data.replace('\u202f', ' ')
    
    # Pattern 1: 24-hour format (e.g., 23/04/2023, 14:30 - )
    pattern_24 = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s-\s'
    
    # Pattern 2: 12-hour format (e.g., 23/04/2023, 2:30 pm - )
    pattern_12 = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s[aApP][mM]\s-\s'
    
    messages = []
    dates = []
    
    # Check which pattern matches
    if len(re.findall(pattern_24, data)) > 0:
        messages = re.split(pattern_24, data)[1:]
        dates = re.findall(pattern_24, data)
        df = pd.DataFrame({'user_message': messages, 'message_date': dates})
        # Try parsing dates with dayfirst=True (common for global whatsapp)
        # Removing the trailing " - " and parsing
        try:
            df['date'] = pd.to_datetime(df['message_date'], format='%d/%m/%Y, %H:%M - ')
        except ValueError:
             # Fallback for short year or other variations
             df['message_date'] = df['message_date'].str.replace(' - ', '')
             df['date'] = pd.to_datetime(df['message_date'], dayfirst=True)

    elif len(re.findall(pattern_12, data)) > 0:
        messages = re.split(pattern_12, data)[1:]
        dates = re.findall(pattern_12, data)
        df = pd.DataFrame({'user_message': messages, 'message_date': dates})
        
        # Clean up the date string
        df['message_date'] = df['message_date'].str.replace(' - ', '').str.strip()
        
        # Try parsing with different format variations
        parsed = False
        for date_fmt in ['%d/%m/%Y, %I:%M %p', '%d/%m/%y, %I:%M %p', '%m/%d/%Y, %I:%M %p', '%m/%d/%y, %I:%M %p']:
            try:
                df['date'] = pd.to_datetime(df['message_date'], format=date_fmt)
                parsed = True
                break
            except (ValueError, pd.errors.ParserError):
                continue
        
        if not parsed:
            # Last resort - let pandas infer
            try:
                df['date'] = pd.to_datetime(df['message_date'])
            except:
                return pd.DataFrame()
    
    else:
        # Return empty dataframe if no pattern matches
        return pd.DataFrame()

    if df.empty:
        return df

    users = []
    cleaned_messages = []
    for message in df['user_message']:
        entry = re.split('([\w\W]+?):\s', message)
        if entry[1:]:  # user name
            users.append(entry[1])
            cleaned_messages.append(" ".join(entry[2:]))
        else:
            users.append('group_notification')
            cleaned_messages.append(entry[0])

    df['user'] = users
    df['message'] = cleaned_messages
    df.drop(columns=['user_message', 'message_date'], inplace=True)

    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    period = []
    for hour in df[['day_name', 'hour']]['hour']:
        if hour == 23:
            period.append(str(hour) + "-" + str('00'))
        elif hour == 0:
            period.append(str('00') + "-" + str(hour + 1))
        else:
            period.append(str(hour) + "-" + str(hour + 1))

    df['period'] = period

    return df