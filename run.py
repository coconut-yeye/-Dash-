"""
快速启动脚本
检查数据文件是否存在，如果不存在则生成示例数据
"""

import os
import subprocess
import sys

def main():
    data_file = "data/imdb_movies.csv"
    
    # 检查数据文件是否存在
    if not os.path.exists(data_file):
        print("数据文件不存在，正在生成示例数据...")
        try:
            import generate_sample_data
            generate_sample_data.generate_sample_data(1000)
            print("示例数据生成完成！")
        except Exception as e:
            print(f"生成数据时出错: {e}")
            sys.exit(1)
    else:
        print(f"数据文件已存在: {data_file}")
    
    # 启动 Dash 应用
    print("\n正在启动 Dash 应用...")
    print("请在浏览器中访问: http://localhost:8050")
    print("按 Ctrl+C 停止服务器\n")
    
    try:
        import app
        app.app.run_server(debug=True, host='0.0.0.0', port=8050)
    except KeyboardInterrupt:
        print("\n\n服务器已停止")
    except Exception as e:
        print(f"\n启动应用时出错: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()

