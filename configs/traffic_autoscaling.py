import pulumi_aws as aws

def configure(asg):
    # === 1. Crear políticas ===
    scale_up_policy = aws.autoscaling.Policy("traffic-scale-up",
        adjustment_type="ChangeInCapacity",
        autoscaling_group_name=asg.name,
        scaling_adjustment=1
    )

    scale_down_policy = aws.autoscaling.Policy("traffic-scale-down",
        adjustment_type="ChangeInCapacity",
        autoscaling_group_name=asg.name,
        scaling_adjustment=-1
    )

    # === 2. Crear métricas personalizadas simulando tráfico HTTP ===
    aws.cloudwatch.MetricAlarm("traffic-high",
        comparison_operator="GreaterThanThreshold",
        evaluation_periods=2,
        metric_name="RequestCount",
        namespace="MyApp/Traffic",
        period=60,
        statistic="Sum",
        threshold=200,  # más de 200 peticiones/minuto
        alarm_description="Escala hacia arriba si el tráfico supera 200 requests/minuto",
        dimensions={"AutoScalingGroupName": asg.name},
        alarm_actions=[scale_up_policy.arn]
    )

    aws.cloudwatch.MetricAlarm("traffic-low",
        comparison_operator="LessThanThreshold",
        evaluation_periods=2,
        metric_name="RequestCount",
        namespace="MyApp/Traffic",
        period=60,
        statistic="Sum",
        threshold=50,  # menos de 50 peticiones/minuto
        alarm_description="Reduce instancias si el tráfico baja de 50 requests/minuto",
        dimensions={"AutoScalingGroupName": asg.name},
        alarm_actions=[scale_down_policy.arn]
    )
