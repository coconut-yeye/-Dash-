"""
生成示例 IMDB 电影数据
用于演示商业多维指标分析
"""

import pandas as pd
import numpy as np
import os

def generate_sample_data(n_movies=1000):
    """生成示例电影数据"""
    
    # 电影类型列表
    genres_list = [
        'Action', 'Adventure', 'Animation', 'Biography', 'Comedy',
        'Crime', 'Drama', 'Family', 'Fantasy', 'Film-Noir',
        'History', 'Horror', 'Music', 'Musical', 'Mystery',
        'Romance', 'Sci-Fi', 'Sport', 'Thriller', 'War', 'Western'
    ]
    
    # 生成电影标题
    titles = [f"Movie_{i+1}" for i in range(n_movies)]
    
    # 生成数据
    data = []
    np.random.seed(42)  # 确保可重复性
    
    for i, title in enumerate(titles):
        # 每个电影有1-4个类型
        n_genres = np.random.randint(1, 5)
        selected_genres = np.random.choice(genres_list, size=n_genres, replace=False)
        
        # 生成评分（3.0-9.5之间，正态分布）
        rating = np.random.normal(6.5, 1.5)
        rating = max(3.0, min(9.5, rating))
        rating = round(rating, 1)
        
        # 为每个类型组合创建一行
        genres_str = '|'.join(selected_genres)
        data.append({
            'title': title,
            'genres': genres_str,
            'rating': rating
        })
    
    df = pd.DataFrame(data)
    
    # 保存数据
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/imdb_movies.csv', index=False, encoding='utf-8')
    print(f"[成功] 已生成 {n_movies} 条电影数据到 data/imdb_movies.csv")
    print(f"[数据预览]:")
    print(df.head(10))
    print(f"\n[统计信息]:")
    print(f"   - 总电影数: {df['title'].nunique()}")
    print(f"   - 平均评分: {df['rating'].mean():.2f}")
    print(f"   - 评分范围: {df['rating'].min():.1f} - {df['rating'].max():.1f}")

if __name__ == '__main__':
    generate_sample_data(1000)

