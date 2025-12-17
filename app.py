"""
基于 Dash 的商业多维指标交互式可视化仪表盘
使用 IMDB 数据集模拟商业多维指标分析
"""

import dash
from dash import dcc, html, Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import os

# 初始化 Dash 应用
app = dash.Dash(__name__)
app.title = "商业多维指标仪表盘"

# 加载数据
def load_data():
    """加载并处理数据"""
    data_path = "data/imdb_movies.csv"
    
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"数据文件不存在: {data_path}")
    
    df = pd.read_csv(data_path)
    
    # 确保必要的列存在
    required_cols = ['title', 'genres', 'rating']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(f"缺少必要的列: {missing_cols}")
    
    # 处理类型数据
    df = df[required_cols].copy()
    df = df.dropna(subset=['genres', 'rating'])  # 删除缺失值
    
    # 处理类型字符串
    df['genres'] = df['genres'].astype(str).str.split('|')
    df = df.explode('genres')
    df = df[df['genres'] != 'nan']  # 移除无效类型
    
    # 确保 rating 是数值类型
    df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
    df = df.dropna(subset=['rating'])
    
    return df

# 加载数据
try:
    df = load_data()
except Exception as e:
    print(f"数据加载错误: {e}")
    df = pd.DataFrame()

# 计算基础指标
def calculate_metrics(df_filtered):
    """计算关键指标"""
    if df_filtered.empty:
        return {
            'total_movies': 0,
            'avg_rating': 0,
            'total_genres': 0,
            'top_genre': 'N/A'
        }
    
    total_movies = df_filtered['title'].nunique()
    avg_rating = df_filtered['rating'].mean()
    total_genres = df_filtered['genres'].nunique()
    top_genre = df_filtered['genres'].value_counts().index[0] if not df_filtered.empty else 'N/A'
    
    return {
        'total_movies': total_movies,
        'avg_rating': round(avg_rating, 2),
        'total_genres': total_genres,
        'top_genre': top_genre
    }

# 获取所有类型选项
def get_genre_options():
    """获取所有类型选项"""
    if df.empty:
        return []
    genres = sorted(df['genres'].unique())
    return [{'label': genre, 'value': genre} for genre in genres]

# 应用布局
app.layout = html.Div([
    html.Div([
        html.H1("商业多维指标交互式可视化仪表盘", 
                style={'textAlign': 'center', 'marginBottom': '30px', 'color': '#2c3e50'}),
        
        # KPI 指标面板
        html.Div([
            html.Div([
                html.H3(id='kpi-total-movies', children='0'),
                html.P('商品总数', style={'margin': '0', 'color': '#7f8c8d'})
            ], className='kpi-card', style={
                'flex': '1', 'padding': '20px', 'margin': '10px', 
                'background': '#ecf0f1', 'borderRadius': '10px', 'textAlign': 'center'
            }),
            html.Div([
                html.H3(id='kpi-avg-rating', children='0.0'),
                html.P('平均评分', style={'margin': '0', 'color': '#7f8c8d'})
            ], className='kpi-card', style={
                'flex': '1', 'padding': '20px', 'margin': '10px', 
                'background': '#ecf0f1', 'borderRadius': '10px', 'textAlign': 'center'
            }),
            html.Div([
                html.H3(id='kpi-total-genres', children='0'),
                html.P('类型数量', style={'margin': '0', 'color': '#7f8c8d'})
            ], className='kpi-card', style={
                'flex': '1', 'padding': '20px', 'margin': '10px', 
                'background': '#ecf0f1', 'borderRadius': '10px', 'textAlign': 'center'
            }),
            html.Div([
                html.H3(id='kpi-top-genre', children='N/A', style={'fontSize': '1.2em'}),
                html.P('热门类型', style={'margin': '0', 'color': '#7f8c8d'})
            ], className='kpi-card', style={
                'flex': '1', 'padding': '20px', 'margin': '10px', 
                'background': '#ecf0f1', 'borderRadius': '10px', 'textAlign': 'center'
            }),
        ], style={'display': 'flex', 'flexWrap': 'wrap', 'marginBottom': '30px'}),
        
        # 控制面板
        html.Div([
            html.Div([
                html.Label('选择类型（可多选）:', style={'fontWeight': 'bold', 'marginBottom': '10px'}),
                dcc.Dropdown(
                    id='genre-filter',
                    options=get_genre_options(),
                    value=None,  # 默认选择所有
                    multi=True,
                    placeholder='选择类型进行过滤...',
                    style={'width': '100%'}
                ),
            ], style={'flex': '1', 'margin': '10px'}),
            
            html.Div([
                html.Label('主题切换:', style={'fontWeight': 'bold', 'marginBottom': '10px'}),
                dcc.Dropdown(
                    id='theme-selector',
                    options=[
                        {'label': '默认主题', 'value': 'default'},
                        {'label': '深色主题', 'value': 'dark'},
                        {'label': '明亮主题', 'value': 'light'},
                    ],
                    value='default',
                    style={'width': '100%'}
                ),
            ], style={'flex': '1', 'margin': '10px'}),
        ], style={'display': 'flex', 'flexWrap': 'wrap', 'marginBottom': '30px', 
                  'padding': '20px', 'background': '#f8f9fa', 'borderRadius': '10px'}),
        
        # 图表区域
        html.Div([
            html.Div([
                dcc.Graph(id='genre-count-chart')
            ], style={'width': '50%', 'display': 'inline-block', 'padding': '10px'}),
            html.Div([
                dcc.Graph(id='rating-distribution-chart')
            ], style={'width': '50%', 'display': 'inline-block', 'padding': '10px'}),
        ], style={'marginBottom': '30px'}),
        
        html.Div([
            dcc.Graph(id='genre-rating-chart')
        ], style={'marginBottom': '30px'}),
        
        html.Div([
            dcc.Graph(id='genre-combination-chart')
        ], style={'marginBottom': '30px'}),
        
    ], style={'maxWidth': '1400px', 'margin': '0 auto', 'padding': '20px'})
])

# 回调函数：更新所有图表和指标
@callback(
    [Output('genre-count-chart', 'figure'),
     Output('rating-distribution-chart', 'figure'),
     Output('genre-rating-chart', 'figure'),
     Output('genre-combination-chart', 'figure'),
     Output('kpi-total-movies', 'children'),
     Output('kpi-avg-rating', 'children'),
     Output('kpi-total-genres', 'children'),
     Output('kpi-top-genre', 'children')],
    [Input('genre-filter', 'value'),
     Input('theme-selector', 'value')]
)
def update_dashboard(selected_genres, theme):
    """更新仪表盘的所有组件"""
    
    # 过滤数据
    if df.empty:
        empty_fig = go.Figure()
        empty_fig.add_annotation(text="数据未加载", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        return [empty_fig] * 4 + [0, 0.0, 0, 'N/A']
    
    df_filtered = df.copy()
    
    if selected_genres:
        df_filtered = df_filtered[df_filtered['genres'].isin(selected_genres)]
    
    if df_filtered.empty:
        empty_fig = go.Figure()
        empty_fig.add_annotation(text="无数据", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        return [empty_fig] * 4 + [0, 0.0, 0, 'N/A']
    
    # 计算指标
    metrics = calculate_metrics(df_filtered)
    
    # 设置主题颜色
    if theme == 'dark':
        colors = px.colors.sequential.Viridis
        bg_color = '#1e1e1e'
        text_color = '#ffffff'
    elif theme == 'light':
        colors = px.colors.sequential.Blues
        bg_color = '#ffffff'
        text_color = '#000000'
    else:
        colors = px.colors.qualitative.Set3
        bg_color = '#ffffff'
        text_color = '#000000'
    
    # 1. 各类型商品数量柱状图
    genre_counts = df_filtered.groupby('genres').size().reset_index(name='count')
    genre_counts = genre_counts.sort_values('count', ascending=False)
    
    fig1 = px.bar(
        genre_counts, 
        x='genres', 
        y='count',
        title='📊 各类型商品数量分布',
        color='count',
        color_continuous_scale=colors,
        labels={'genres': '类型', 'count': '数量'}
    )
    fig1.update_layout(
        plot_bgcolor=bg_color,
        paper_bgcolor=bg_color,
        font_color=text_color,
        xaxis_tickangle=-45,
        height=400
    )
    
    # 2. 评分分布直方图
    # 处理颜色序列
    if isinstance(colors, list) and len(colors) > 0:
        hist_color = colors[0] if isinstance(colors[0], str) else colors
    else:
        hist_color = colors
    
    fig2 = px.histogram(
        df_filtered,
        x='rating',
        nbins=30,
        title='📈 评分分布直方图',
        color_discrete_sequence=[hist_color] if isinstance(hist_color, str) else None
    )
    fig2.update_layout(
        plot_bgcolor=bg_color,
        paper_bgcolor=bg_color,
        font_color=text_color,
        xaxis_title='评分',
        yaxis_title='频次',
        height=400
    )
    
    # 3. 各类型平均评分
    genre_rating = df_filtered.groupby('genres')['rating'].agg(['mean', 'count']).reset_index()
    genre_rating = genre_rating[genre_rating['count'] >= 5]  # 至少5个样本
    genre_rating = genre_rating.sort_values('mean', ascending=False)
    
    # 如果数据为空，创建空图表
    if genre_rating.empty:
        fig3 = go.Figure()
        fig3.add_annotation(text="数据不足（需要至少5个样本）", xref="paper", yref="paper", 
                           x=0.5, y=0.5, showarrow=False)
        fig3.update_layout(title='🎯 各类型平均评分', height=400,
                          plot_bgcolor=bg_color, paper_bgcolor=bg_color, font_color=text_color)
    else:
        fig3 = px.bar(
            genre_rating,
            x='genres',
            y='mean',
            title='🎯 各类型平均评分',
            color='mean',
            color_continuous_scale=colors,
            labels={'genres': '类型', 'mean': '平均评分'}
        )
        fig3.update_layout(
            plot_bgcolor=bg_color,
            paper_bgcolor=bg_color,
            font_color=text_color,
            xaxis_tickangle=-45,
            height=400
        )
    # 4. 类型组合分析（前10个最常见的组合）
    # 获取每个电影的所有类型组合
    movie_genres = df_filtered.groupby('title')['genres'].apply(list).reset_index()
    movie_genres['genre_combinations'] = movie_genres['genres'].apply(
        lambda x: ' + '.join(sorted(x)) if len(x) > 1 else (x[0] if x else '')
    )
    
    combination_counts = movie_genres['genre_combinations'].value_counts().head(10).reset_index()
    combination_counts.columns = ['combination', 'count']
    
    # 如果数据为空，创建空图表
    if combination_counts.empty:
        fig4 = go.Figure()
        fig4.add_annotation(text="无类型组合数据", xref="paper", yref="paper", 
                           x=0.5, y=0.5, showarrow=False)
        fig4.update_layout(title='🧩 热门类型组合 Top 10', height=400,
                          plot_bgcolor=bg_color, paper_bgcolor=bg_color, font_color=text_color)
    else:
        fig4 = px.bar(
            combination_counts,
            x='count',
            y='combination',
            orientation='h',
            title='🧩 热门类型组合 Top 10',
            color='count',
            color_continuous_scale=colors,
            labels={'combination': '类型组合', 'count': '数量'}
        )
        fig4.update_layout(
            plot_bgcolor=bg_color,
            paper_bgcolor=bg_color,
            font_color=text_color,
            height=400,
            yaxis={'categoryorder': 'total ascending'}
        )
    
    return [
        fig1, fig2, fig3, fig4,
        metrics['total_movies'],
        metrics['avg_rating'],
        metrics['total_genres'],
        metrics['top_genre']
    ]

if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)

