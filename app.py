import streamlit as st
import preprocessor,helper
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import time
plt.style.use('dark_background')

st.set_page_config(layout='wide', page_title="Whatsapp Chat Analyzer", page_icon="💬")

# Custom CSS for UI handling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* Hide Streamlit Menu and Footer but keep sidebar toggle */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Background and Fonts */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        color: #ffffff;
        font-family: 'Inter', sans-serif;
    }
    
    /* Glassmorphism for containers */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    div[data-testid="stMetric"]:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px rgba(0, 212, 255, 0.2);
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    section[data-testid="stSidebar"] > div {
        padding-top: 2rem;
    }
    
    /* Headings with gradient */
    h1 {
        background: linear-gradient(90deg, #00d2ff, #3a7bd5, #00d2ff);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: shine 3s linear infinite;
        font-weight: 700;
    }
    
    @keyframes shine {
        to {
            background-position: 200% center;
        }
    }
    
    h2, h3 {
        color: #f3f3f3 !important;
        font-weight: 600;
    }
    
    /* Buttons with glow effect */
    .stButton>button {
        background: linear-gradient(90deg, #00d2ff 0%, #3a7bd5 100%);
        color: white;
        border: none;
        border-radius: 12px;
        font-weight: bold;
        padding: 0.75rem 2.5rem;
        transition: all 0.3s ease;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton>button:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(0,212,255,0.5);
    }
    
    /* Animated chat bubbles */
    .chat-message {
        padding: 12px 16px;
        margin: 8px 0;
        border-radius: 12px;
        max-width: 70%;
        word-wrap: break-word;
        animation: fadeInUp 0.4s ease forwards;
        opacity: 0;
        transform: translateY(20px);
    }
    
    @keyframes fadeInUp {
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .chat-message:nth-child(1) { animation-delay: 0.05s; }
    .chat-message:nth-child(2) { animation-delay: 0.1s; }
    .chat-message:nth-child(3) { animation-delay: 0.15s; }
    .chat-message:nth-child(4) { animation-delay: 0.2s; }
    .chat-message:nth-child(5) { animation-delay: 0.25s; }
    .chat-message:nth-child(6) { animation-delay: 0.3s; }
    .chat-message:nth-child(7) { animation-delay: 0.35s; }
    .chat-message:nth-child(8) { animation-delay: 0.4s; }
    .chat-message:nth-child(9) { animation-delay: 0.45s; }
    .chat-message:nth-child(10) { animation-delay: 0.5s; }
    
    .chat-message.sent {
        background: linear-gradient(135deg, #005c4b 0%, #00796b 100%);
        margin-left: auto;
        text-align: left;
        border-bottom-right-radius: 4px;
    }
    
    .chat-message.received {
        background: linear-gradient(135deg, #202c33 0%, #2a3942 100%);
        margin-right: auto;
        border-bottom-left-radius: 4px;
    }
    
    .chat-user {
        font-weight: 600;
        color: #25d366;
        font-size: 0.85em;
        margin-bottom: 4px;
    }
    
    .chat-text {
        font-size: 0.95em;
        line-height: 1.4;
    }
    
    .chat-time {
        font-size: 0.7em;
        color: #8696a0;
        margin-top: 4px;
        text-align: right;
    }
    
    .chat-container {
        background: linear-gradient(180deg, #0b141a 0%, #111b21 100%);
        padding: 20px;
        border-radius: 16px;
        max-height: 500px;
        overflow-y: auto;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Summary card */
    .summary-card {
        background: linear-gradient(135deg, rgba(0, 210, 255, 0.1) 0%, rgba(58, 123, 213, 0.1) 100%);
        border: 1px solid rgba(0, 210, 255, 0.3);
        border-radius: 16px;
        padding: 24px;
        margin: 16px 0;
        animation: pulse 2s ease-in-out infinite;
    }
    
    @keyframes pulse {
        0%, 100% { box-shadow: 0 0 20px rgba(0, 210, 255, 0.2); }
        50% { box-shadow: 0 0 40px rgba(0, 210, 255, 0.4); }
    }
    
    .summary-title {
        font-size: 1.5em;
        font-weight: 700;
        color: #00d2ff;
        margin-bottom: 16px;
    }
    
    .summary-item {
        display: flex;
        justify-content: space-between;
        padding: 8px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .summary-label {
        color: #8696a0;
    }
    
    .summary-value {
        color: #ffffff;
        font-weight: 600;
    }
    
    /* Loading animation */
    .loading-container {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 40px;
    }
    
    .loading-dots {
        display: flex;
        gap: 8px;
    }
    
    .loading-dot {
        width: 12px;
        height: 12px;
        background: #00d2ff;
        border-radius: 50%;
        animation: bounce 1.4s ease-in-out infinite both;
    }
    
    .loading-dot:nth-child(1) { animation-delay: -0.32s; }
    .loading-dot:nth-child(2) { animation-delay: -0.16s; }
    .loading-dot:nth-child(3) { animation-delay: 0s; }
    
    @keyframes bounce {
        0%, 80%, 100% { transform: scale(0); }
        40% { transform: scale(1); }
    }
    
    /* Mood indicator */
    .mood-positive { color: #25d366; }
    .mood-negative { color: #ff4b4b; }
    .mood-neutral { color: #8696a0; }
</style>
""", unsafe_allow_html=True)

st.sidebar.title("💬 Chat Analyzer")

uploaded_file = st.sidebar.file_uploader("Choose a file")
if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")
    
    # Show loading animation
    with st.spinner('🔄 Analyzing your chat...'):
        try:
            df = preprocessor.preprocess(data)
        except Exception as e:
            st.error(f"Error parsing chat data: {e}. Please ensure the date format matches standard WhatsApp exports.")
            st.stop()
        
    if df.empty:
        st.error("Could not extract any messages. Please check if the file format is a valid WhatsApp export (txt).")
        st.stop()

    # fetch unique users
    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0,"Overall")

    selected_user = st.sidebar.selectbox("Show analysis wrt",user_list)
    
    # ========== CHAT SUMMARY SECTION ==========
    st.title("📋 Chat Summary")
    
    try:
        summary = helper.get_chat_summary(selected_user, df)
        
        summary_html = f'''
        <div class="summary-card">
            <div class="summary-title">📊 Quick Overview</div>
            <div class="summary-item">
                <span class="summary-label">📅 Date Range</span>
                <span class="summary-value">{summary['date_range']}</span>
            </div>
            <div class="summary-item">
                <span class="summary-label">💬 Total Messages</span>
                <span class="summary-value">{summary['total_messages']:,}</span>
            </div>
            <div class="summary-item">
                <span class="summary-label">👥 Participants</span>
                <span class="summary-value">{summary['unique_users']}</span>
            </div>
            <div class="summary-item">
                <span class="summary-label">🏆 Most Active</span>
                <span class="summary-value">{summary['most_active_user']} ({summary['most_active_count']:,} msgs)</span>
            </div>
            <div class="summary-item">
                <span class="summary-label">😊 Overall Mood</span>
                <span class="summary-value">{summary['overall_mood']}</span>
            </div>
            <div class="summary-item">
                <span class="summary-label">🔥 Top Topics</span>
                <span class="summary-value">{', '.join([t[0] for t in summary['top_topics'][:3]])}</span>
            </div>
        </div>
        '''
        st.markdown(summary_html, unsafe_allow_html=True)
    except Exception as e:
        st.info("Summary will be available after analysis.")
    
    st.markdown("---")
    
    # ========== CHAT PREVIEW SECTION ==========
    st.title("💬 Chat Preview")
    
    # Allow user to select how many messages to display
    num_msgs = st.slider("Number of messages to display", 10, 100, 30)
    
    # Filter messages based on selected user
    if selected_user != "Overall":
        display_df = df[df['user'] == selected_user].tail(num_msgs)
    else:
        display_df = df[df['user'] != 'group_notification'].tail(num_msgs)
    
    # Create chat container with animations
    import html
    
    chat_html = '<div class="chat-container">'
    
    for idx, row in display_df.iterrows():
        user = html.escape(str(row['user']))
        message = html.escape(str(row['message']))
        time_str = row['date'].strftime('%I:%M %p')
        
        # Determine if sent or received
        chat_class = "sent" if user == selected_user and selected_user != "Overall" else "received"
        
        chat_html += f'<div class="chat-message {chat_class}">'
        chat_html += f'<div class="chat-user">{user}</div>'
        chat_html += f'<div class="chat-text">{message}</div>'
        chat_html += f'<div class="chat-time">{time_str}</div>'
        chat_html += '</div>'
    
    chat_html += '</div>'
    st.markdown(chat_html, unsafe_allow_html=True)
    
    st.markdown("---")

    if st.sidebar.button("🚀 Show Analysis"):
        
        # Loading animation
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i in range(100):
            progress_bar.progress(i + 1)
            if i < 20:
                status_text.text("📊 Calculating statistics...")
            elif i < 40:
                status_text.text("📈 Generating timelines...")
            elif i < 60:
                status_text.text("😊 Analyzing sentiments...")
            elif i < 80:
                status_text.text("☁️ Creating word clouds...")
            else:
                status_text.text("✨ Finalizing analysis...")
            time.sleep(0.02)
        
        status_text.empty()
        progress_bar.empty()
        
        # Stats Area
        try:
            num_messages, words, num_media_messages, num_links = helper.fetch_stats(selected_user,df)
            st.title("📊 Top Statistics")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Messages", f"{num_messages:,}")
            with col2:
                st.metric("Total Words", f"{words:,}")
            with col3:
                st.metric("Media Shared", f"{num_media_messages:,}")
            with col4:
                st.metric("Links Shared", f"{num_links:,}")
        except Exception as e:
            st.error(f"Error calculating statistics: {e}")

        st.markdown("---")
        
        # ========== HOURLY ACTIVITY (Peak Chat Hours) ==========
        try:
            st.title("� Peak Chat Hours")
            st.caption("Discover when you chat the most throughout the day")
            
            hourly_data = helper.hourly_activity(selected_user, df)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Create beautiful polar/radial chart
                fig = go.Figure()
                
                # Create a polar bar chart (clock-style)
                fig.add_trace(go.Barpolar(
                    r=hourly_data['message_count'],
                    theta=hourly_data['time_label'],
                    marker_color=hourly_data['message_count'],
                    marker_colorscale='Viridis',
                    marker_line_color='white',
                    marker_line_width=1,
                    opacity=0.8,
                    hovertemplate='<b>%{theta}</b><br>Messages: %{r:,.0f}<extra></extra>'
                ))
                
                fig.update_layout(
                    template='plotly_dark',
                    paper_bgcolor='rgba(0,0,0,0)',
                    polar=dict(
                        radialaxis=dict(
                            visible=True,
                            showticklabels=True,
                            tickfont=dict(color='#8696a0')
                        ),
                        angularaxis=dict(
                            tickfont=dict(size=10, color='#ffffff'),
                            rotation=90,
                            direction='clockwise'
                        ),
                        bgcolor='rgba(0,0,0,0)'
                    ),
                    showlegend=False,
                    height=500
                )
                
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Find peak hour
                peak_hour = hourly_data.loc[hourly_data['message_count'].idxmax()]
                
                st.markdown(f"""
                <div class="summary-card" style="text-align: center;">
                    <div style="font-size: 3em; margin-bottom: 10px;">⏰</div>
                    <div style="font-size: 1.2em; color: #8696a0;">Peak Chat Time</div>
                    <div style="font-size: 2em; font-weight: bold; color: #00d2ff;">{peak_hour['time_label']}</div>
                    <div style="font-size: 0.9em; color: #25d366;">{int(peak_hour['message_count']):,} messages</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Period breakdown
                period_data = hourly_data.groupby('period')['message_count'].sum().reset_index()
                period_data = period_data.sort_values('message_count', ascending=False)
                
                st.markdown("<br>", unsafe_allow_html=True)
                st.subheader("📊 Activity by Period")
                
                fig_period = px.pie(
                    period_data,
                    values='message_count',
                    names='period',
                    color_discrete_sequence=['#FFB74D', '#4FC3F7', '#81C784', '#7986CB'],
                    hole=0.5
                )
                fig_period.update_layout(
                    template='plotly_dark',
                    paper_bgcolor='rgba(0,0,0,0)',
                    showlegend=True,
                    legend=dict(orientation='h', yanchor='bottom', y=-0.2)
                )
                fig_period.update_traces(
                    textposition='inside',
                    textinfo='percent'
                )
                st.plotly_chart(fig_period, use_container_width=True)
            
            # Also show as a bar chart for clearer comparison
            st.subheader("📈 Hourly Message Distribution")
            
            fig_bar = px.bar(
                hourly_data,
                x='time_label',
                y='message_count',
                color='message_count',
                color_continuous_scale='Viridis',
                labels={'message_count': 'Messages', 'time_label': 'Time'}
            )
            fig_bar.update_traces(
                hovertemplate='<b>%{x}</b><br>Messages: %{y:,.0f}<extra></extra>'
            )
            fig_bar.update_layout(
                template='plotly_dark',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_tickangle=-45,
                showlegend=False,
                coloraxis_showscale=False,
                height=350
            )
            
            st.plotly_chart(fig_bar, use_container_width=True)
                    
        except Exception as e:
            st.error(f"Error generating Hourly Activity: {e}")
        
        st.markdown("---")

        # Monthly timeline with Plotly
        try:
            st.title("📅 Monthly Timeline")
            timeline = helper.monthly_timeline(selected_user,df)
            
            fig = px.line(
                timeline, 
                x='time', 
                y='message',
                markers=True,
                title=None
            )
            fig.update_traces(
                line_color='#00d2ff',
                marker=dict(size=10, color='#3a7bd5'),
                hovertemplate='<b>Month:</b> %{x}<br><b>Messages:</b> %{y}<extra></extra>'
            )
            fig.update_layout(
                template='plotly_dark',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Month",
                yaxis_title="Messages",
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error generating Monthly Timeline: {e}")

        # Daily timeline with Plotly
        try:
            st.title("📆 Daily Timeline")
            daily_timeline = helper.daily_timeline(selected_user, df)
            
            fig = px.area(
                daily_timeline,
                x='only_date',
                y='message',
                title=None
            )
            fig.update_traces(
                line_color='#25d366',
                fillcolor='rgba(37, 211, 102, 0.3)',
                hovertemplate='<b>Date:</b> %{x}<br><b>Messages:</b> %{y}<extra></extra>'
            )
            fig.update_layout(
                template='plotly_dark',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Date",
                yaxis_title="Messages",
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error generating Daily Timeline: {e}")

        # Activity map with Plotly
        try:
            st.title('📊 Activity Map')
            col1,col2 = st.columns(2)

            with col1:
                st.subheader("Most busy day")
                busy_day = helper.week_activity_map(selected_user,df)
                
                fig = px.bar(
                    x=busy_day.index,
                    y=busy_day.values,
                    color=busy_day.values,
                    color_continuous_scale='Viridis'
                )
                fig.update_traces(
                    hovertemplate='<b>%{x}</b><br>Messages: %{y}<extra></extra>'
                )
                fig.update_layout(
                    template='plotly_dark',
                    paper_bgcolor='rgba(0,0,0,0)',
                    showlegend=False,
                    coloraxis_showscale=False
                )
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                st.subheader("Most busy month")
                busy_month = helper.month_activity_map(selected_user, df)
                
                fig = px.bar(
                    x=busy_month.index,
                    y=busy_month.values,
                    color=busy_month.values,
                    color_continuous_scale='Plasma'
                )
                fig.update_traces(
                    hovertemplate='<b>%{x}</b><br>Messages: %{y}<extra></extra>'
                )
                fig.update_layout(
                    template='plotly_dark',
                    paper_bgcolor='rgba(0,0,0,0)',
                    showlegend=False,
                    coloraxis_showscale=False
                )
                st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error generating Activity Map: {e}")

        # Heatmap with Plotly
        try:
            st.title("🔥 Weekly Activity Heatmap")
            user_heatmap = helper.activity_heatmap(selected_user,df)
            if not user_heatmap.empty:
                fig = px.imshow(
                    user_heatmap,
                    color_continuous_scale='Viridis',
                    aspect='auto'
                )
                fig.update_layout(
                    template='plotly_dark',
                    paper_bgcolor='rgba(0,0,0,0)',
                    xaxis_title="Hour",
                    yaxis_title="Day"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data for heatmap.")
        except Exception as e:
            st.error(f"Error generating Heatmap: {e}")

        # Most busy users
        if selected_user == 'Overall':
            try:
                st.title('👥 Most Busy Users')
                x,new_df = helper.most_busy_users(df)
                
                col1, col2 = st.columns(2)

                with col1:
                    fig = px.bar(
                        x=x.index,
                        y=x.values,
                        color=x.values,
                        color_continuous_scale='Blues'
                    )
                    fig.update_traces(
                        hovertemplate='<b>%{x}</b><br>Messages: %{y}<extra></extra>'
                    )
                    fig.update_layout(
                        template='plotly_dark',
                        paper_bgcolor='rgba(0,0,0,0)',
                        showlegend=False,
                        coloraxis_showscale=False
                    )
                    st.plotly_chart(fig, use_container_width=True)
                with col2:
                    st.dataframe(new_df, use_container_width=True)
            except Exception as e:
                st.error(f"Error generating busy users: {e}")

        # WordCloud
        try:
            st.title("☁️ Word Cloud")
            df_wc = helper.create_wordcloud(selected_user,df)
            fig,ax = plt.subplots(figsize=(10, 6))
            ax.imshow(df_wc)
            ax.axis("off")
            st.pyplot(fig)
        except ValueError:
            st.info("Not enough text data to generate a WordCloud.")
        except Exception as e:
            st.error(f"Error generating WordCloud: {e}")

        # Most common words with Plotly
        try:
            most_common_df = helper.most_common_words(selected_user,df)
            if not most_common_df.empty:
                st.title('📝 Most Common Words')
                
                fig = px.bar(
                    most_common_df,
                    x=1,
                    y=0,
                    orientation='h',
                    color=1,
                    color_continuous_scale='Viridis'
                )
                fig.update_traces(
                    hovertemplate='<b>%{y}</b><br>Count: %{x}<extra></extra>'
                )
                fig.update_layout(
                    template='plotly_dark',
                    paper_bgcolor='rgba(0,0,0,0)',
                    yaxis={'categoryorder':'total ascending'},
                    showlegend=False,
                    coloraxis_showscale=False,
                    xaxis_title="Count",
                    yaxis_title="Word"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No common words found.")
        except Exception as e:
            st.error(f"Error finding common words: {e}")

        # Emoji analysis with Plotly
        try:
            emoji_df = helper.emoji_helper(selected_user,df)
            if not emoji_df.empty:
                st.title("😀 Emoji Analysis")

                col1,col2 = st.columns(2)

                with col1:
                    st.dataframe(emoji_df.head(10), use_container_width=True)
                with col2:
                    fig = px.pie(
                        emoji_df.head(10),
                        values=1,
                        names=0,
                        hole=0.3
                    )
                    fig.update_layout(
                        template='plotly_dark',
                        paper_bgcolor='rgba(0,0,0,0)'
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No emojis found in the chat.")
        except Exception as e:
            st.error(f"Error generating Emoji analysis: {e}")
        
        # Footer
        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; color: #8696a0; padding: 20px;">
            Developed by HEMANG BODANA | WhatsApp Chat Analyzer
        </div>
        """, unsafe_allow_html=True)
