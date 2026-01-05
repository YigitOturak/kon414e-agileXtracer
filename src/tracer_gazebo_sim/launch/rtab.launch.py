from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    
    # 1. Kamera 1 için RGBD Senkronizasyonu
    # Bu node, ham resim ve derinliği alıp 'rgbd_image' mesajı üretir.
    rgbd_sync_1 = Node(
        package='rtabmap_sync',
        executable='rgbd_sync',
        name='rgbd_sync1',
        output='screen',
        parameters=[{
            'approx_sync': True,
            'use_sim_time': use_sim_time,
            'queue_size': 10,
        }],
        remappings=[
            ('rgb/image', '/camera1/color/image_raw'),
            ('depth/image', '/camera1/aligned_depth_to_color/image_raw'),
            ('rgb/camera_info', '/camera1/color/camera_info'),
            ('rgbd_image', '/rtabmap/rgbd_image0') # Çıktı ismi önemli
        ]
    )

    # 2. Kamera 2 için RGBD Senkronizasyonu
    rgbd_sync_2 = Node(
        package='rtabmap_sync',
        executable='rgbd_sync',
        name='rgbd_sync2',
        output='screen',
        parameters=[{
            'approx_sync': True,
            'use_sim_time': use_sim_time,
            'queue_size': 10,
        }],
        remappings=[
            ('rgb/image', '/camera2/color/image_raw'),
            ('depth/image', '/camera2/aligned_depth_to_color/image_raw'),
            ('rgb/camera_info', '/camera2/color/camera_info'),
            ('rgbd_image', '/rtabmap/rgbd_image1') # Çıktı ismi önemli
        ]
    )

    # 3. Ana RTAB-Map Düğümü (Mapping veya SLAM)
    rtabmap_node = Node(
        package='rtabmap_slam', # Veya sadece odometri için rtabmap_odom
        executable='rtabmap',
        name='rtabmap',
        output='screen',
        parameters=[{
            'subscribe_depth': False, # RGBD image kullandığımız için false
            'subscribe_rgbd': True,   # RGBD image kullanıyoruz
            'rgbd_cameras': 2,        # Kritik Parametre: Kamera sayısı
            'frame_id': 'base_link',
            'map_frame_id': 'map',
            'odom_frame_id': 'odom',
            'approx_sync': True,
            
            # Parametre optimizasyonları (ADAS projen için önemli olabilir)
            'Vis/EstimationType': '1', # 0=3D->3D, 1=3D->2D (PnP)
            'Vis/MinInliers': '15',
            'Mem/IncrementalMemory': 'true',
        }],
        remappings=[
            ('rgbd_image0', '/rtabmap/rgbd_image0'),
            ('rgbd_image1', '/rtabmap/rgbd_image1'),
            # Eğer harici bir odometri (tekerlek odometrisi) kullanıyorsan:
            ('odom', '/odometry/filtered') 
        ],
        arguments=['-d'] # Veritabanını silip sıfırdan başlamak için
    )

    # Görselleştirme (İsteğe bağlı)
    rtabmap_viz = Node(
        package='rtabmap_viz',
        executable='rtabmap_viz',
        output='screen',
        parameters=[{
            'subscribe_rgbd': True,
            'subscribe_odom_info': True,
            'frame_id': 'base_link',
            'rgbd_cameras': 2,
        }],
        remappings=[
            ('rgbd_image0', '/rtabmap/rgbd_image0'),
            ('rgbd_image1', '/rtabmap/rgbd_image1'),
        ]
    )

    return LaunchDescription([
        rgbd_sync_1,
        rgbd_sync_2,
        rtabmap_node,
        # rtabmap_viz # Görselleştirmeyi açmak istersen comment'i kaldır
    ])