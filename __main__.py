import pulumi
import pulumi_aws as aws
from dotenv import load_dotenv
import os
import base64

# === 1. Cargar variables de entorno ===
load_dotenv()

region = os.getenv("AWS_REGION", "us-east-1")
instance_type = os.getenv("INSTANCE_TYPE", "t2.micro")
key_name = os.getenv("KEY_PAIR_NAME", "mi-llave-ec2")
min_size = int(os.getenv("MIN_SIZE", "1"))
max_size = int(os.getenv("MAX_SIZE", "3"))
desired_capacity = int(os.getenv("DESIRED_CAPACITY", "1"))
mode = os.getenv("AUTOSCALING_MODE", "cpu")

# === 2. Seleccionar AMI por región ===
ami_map = {
    "us-east-1": "ami-0c02fb55956c7d316",
    "us-east-2": "ami-05fb0b8c1424f266b",
    "us-west-1": "ami-0bdb828fd58c52235",
    "us-west-2": "ami-08962a4068733a2b6",
}

ami_id = ami_map.get(region, "ami-05fb0b8c1424f266b")

# === 3. Crear VPC y Subred ===
vpc = aws.ec2.Vpc("main-vpc",
    cidr_block="10.0.0.0/16",
    enable_dns_support=True,
    enable_dns_hostnames=True
)

subnet = aws.ec2.Subnet("public-subnet",
    vpc_id=vpc.id,
    cidr_block="10.0.1.0/24",
    map_public_ip_on_launch=True,
)

# === 4. Internet Gateway + Ruta ===
igw = aws.ec2.InternetGateway("igw", vpc_id=vpc.id)

route_table = aws.ec2.RouteTable("route-table",
    vpc_id=vpc.id,
    routes=[{"cidr_block": "0.0.0.0/0", "gateway_id": igw.id}]
)

aws.ec2.RouteTableAssociation("route-association",
    route_table_id=route_table.id,
    subnet_id=subnet.id
)

# === 5. Security Group ===
sg = aws.ec2.SecurityGroup("web-sg",
    vpc_id=vpc.id,
    description="Allow HTTP and SSH",
    ingress=[
        {"protocol": "tcp", "from_port": 22, "to_port": 22, "cidr_blocks": ["0.0.0.0/0"]},
        {"protocol": "tcp", "from_port": 80, "to_port": 80, "cidr_blocks": ["0.0.0.0/0"]}
    ],
    egress=[{"protocol": "-1", "from_port": 0, "to_port": 0, "cidr_blocks": ["0.0.0.0/0"]}]
)

# === 6. Launch Template ===
user_data_script = """#!/bin/bash
sudo yum update -y
sudo yum install -y httpd stress
sudo systemctl enable httpd
sudo systemctl start httpd
echo "<h1>Hola desde EC2 con AutoScaling y Pulumi!</h1>" > /var/www/html/index.html
"""

user_data_b64 = base64.b64encode(user_data_script.encode("utf-8")).decode("utf-8")

lt = aws.ec2.LaunchTemplate("web-template",
    image_id=ami_id,
    instance_type=instance_type,
    key_name=key_name,
    vpc_security_group_ids=[sg.id],
    user_data=user_data_b64
)

# === 7. Auto Scaling Group (sin LB) ===
asg = aws.autoscaling.Group("web-asg",
    desired_capacity=desired_capacity,
    min_size=min_size,
    max_size=max_size,
    vpc_zone_identifiers=[subnet.id],
    launch_template=aws.autoscaling.GroupLaunchTemplateArgs(
        id=lt.id,
        version="$Latest"
    ),
    health_check_type="EC2"
)

# === 8. Configurar tipo de AutoScaling ===
if mode == "cpu":
    import configs.cpu_autoscaling as autoscale
elif mode == "scheduled":
    import configs.scheduled_autoscaling as autoscale
elif mode == "custom":
    import configs.custom_autoscaling as autoscale
else:
    raise Exception("Modo desconocido. Usa cpu | scheduled | custom.")

autoscale.configure(asg)

# === 9. Outputs ===
pulumi.export("region", region)
pulumi.export("auto_scaling_group_name", asg.name)
pulumi.export("vpc_id", vpc.id)
pulumi.export("subnet_id", subnet.id)
pulumi.export("security_group_id", sg.id)
