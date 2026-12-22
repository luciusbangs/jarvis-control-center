<?php
/* Plugin Name: JARVIS Scout Receipt (Reference) */
register_activation_hook(__FILE__, function(){
  add_role('jarvis_pulse_writer','JARVIS Pulse Writer',
    ['read'=>true,'jarvis_pulse'=>true]);
  add_option('jarvis_public_pulse_ms','0','','no');
});
add_action('rest_api_init', function(){
  register_rest_route('jarvis/v1','/heartbeat',[
    ['methods'=>'GET','permission_callback'=>'__return_true',
     'callback'=>function(){
       global $wpdb;
       $t=(int)$wpdb->get_var($wpdb->prepare(
         "SELECT option_value FROM {$wpdb->options} WHERE option_name=%s",
         'jarvis_public_pulse_ms'));
       $now=(int)floor(microtime(true)*1000);
       $r=new WP_REST_Response(['version'=>1,
          'state'=>($t>0 && $t<=$now && $now-$t<12000)?'recent':'standby',
          'lastPulseAtMs'=>$t]);
       $r->header('Cache-Control','no-store'); return $r;
     }],
    ['methods'=>'POST',
     'permission_callback'=>function(){return current_user_can('jarvis_pulse');},
     'callback'=>function($req){
       global $wpdb;
       $at=$req->get_param('observedAtMs'); $now=(int)floor(microtime(true)*1000);
       if(!is_int($at)||$at>$now||$now-$at>30000)
         return new WP_Error('pulse_stale','Invalid timestamp',['status'=>400]);
       $n=$wpdb->query($wpdb->prepare(
         "UPDATE {$wpdb->options} SET option_value=%s WHERE option_name=%s
          AND CAST(option_value AS UNSIGNED) < %d",
          (string)$at,'jarvis_public_pulse_ms',$at));
       if($n!==1)return new WP_Error('pulse_conflict','Not accepted',['status'=>409]);
       return new WP_REST_Response(['accepted'=>true,'observedAtMs'=>$at],202);
     }]
  ]);
});
