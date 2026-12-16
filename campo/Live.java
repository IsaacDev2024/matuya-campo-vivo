import BESA.Kernel.Agent.*;
import BESA.Kernel.Agent.Event.*;
import BESA.Kernel.System.AdmBESA;
import com.google.gson.Gson;
import java.util.*;
import java.util.concurrent.*;

/** One BESA agent per active farmer. No priorities are computed by the viewer. */
public class Live {
    static final Gson json = new Gson();
    static class Plot {
        double x, y;
        String crop;
        int version;
        double growth;
        boolean alert, dry, urgent;
    }
    static class Mind extends StateBESA {
        int id, goal = -1, visits, progress, focus = -1, revision;
        long[] last;
        int[] seen;
        double x,y,energy=90,hunger=12,fatigue=10,motivation=85,risk;
        int knowledge, sleepMinutes;
        boolean indoors;
        String task = "Esperando", action = "Libre", reason = "Sin cultivos";
        String effect = "";
    }
    static class Perception extends DataBESA {
        Plot[] plots;
        long tick;
        int minute;
        boolean[] reserved;
    }
    static class World {
        Plot[] plots;
        long tick;
        int minute;
        Mind[] farmers;
    }
    static final BlockingQueue<Mind> replies = new LinkedBlockingQueue<>();

    public static class React extends GuardBESA {
        public void funcExecGuard(EventBESA event) {
            Mind m = (Mind)getAgent().getState();
            Perception p = (Perception)event.getData();
            decide(m,p);
            replies.add(m);
        }

        static final double STRIDE=.72, HOME_X=-7.62, HOME_Y=5.03;

        boolean walk(Mind m,double x,double y){
            double dx=x-m.x,dy=y-m.y,distance=Math.hypot(dx,dy);
            double fraction=distance>STRIDE ? STRIDE/distance : 1;
            m.x+=dx*fraction;
            m.y+=dy*fraction;
            return distance>STRIDE;
        }

        void routine(Mind m,String action,String reason,boolean goHome){
            m.focus=m.goal=-1;
            m.progress=0;
            m.task=action;
            m.reason=reason;
            if(goHome && walk(m,HOME_X,HOME_Y)){
                m.action="Volviendo a casa";
                m.energy=Math.max(0,m.energy-.07);
                return;
            }
            m.indoors=goHome;
            m.action=action;
            boolean sleeping=action.equals("Durmiendo");
            if(sleeping)m.sleepMinutes++;
            m.energy=Math.min(100,m.energy+(sleeping?.16:.05));
            if(action.equals("Desayunando") || action.equals("Almorzando") || action.equals("Cenando"))
                m.hunger=Math.max(0,m.hunger-2);
        }

        void plan(Mind m, Perception p) {
            m.effect = "";
            m.indoors=false;
            int t=p.minute;
            m.hunger=Math.min(100,m.hunger+.09);
            m.risk=0;
            for(int i=0;i<p.plots.length;i++){
                Plot z=p.plots[i];
                if(!p.reserved[i] && !z.crop.equals("empty"))
                    m.risk=Math.max(m.risk,z.urgent?100:z.alert?65:z.dry?30:0);
            }
            boolean emergency=m.risk==100 && (m.energy>=35 || (m.reason.equals("Alerta urgente") && m.energy>=15));
            if(!emergency){
                if(t<300 || t>=1260){ routine(m,"Durmiendo","Descanso nocturno",true); return; }
                if(t<330){ routine(m,"Despertando","Inicio del día",true); return; }
                if(t<360){ routine(m,"Desayunando","Desayuno y planificación",true); return; }
                if(t>=1080){
                    routine(m,t<1140?"Descansando":t<1170?"Cenando":"En familia","Fin de jornada",true);
                    return;
                }
                if(t>=720 && t<840){
                    routine(m,t<765?"Almorzando":"Descansando","Pausa de mediodía",false);
                    return;
                }
                if(m.energy<15 || (m.action.equals("Recuperándose") && m.energy<25)){
                    routine(m,"Recuperándose","Fatiga",false); return;
                }
            }
            m.energy=Math.max(0,m.energy-.095-m.hunger*.0003);
            int target = -1;
            double best = -1e9;
            String task = "Esperando", reason = "Sin parcelas disponibles";
            for(int i=0;i<p.plots.length;i++){
                Plot z = p.plots[i];
                if(p.reserved[i] || z.crop.equals("empty")) continue;
                boolean fresh = m.seen[i] != z.version;
                double rank = z.urgent ? 6 : z.alert ? 5 : z.dry ? 4 : z.growth>=100 ? 3 : fresh ? 2 : 1;
                double distance = Math.hypot(z.x-m.x,z.y-m.y);
                double score = rank*1000 + Math.min(150,(p.tick-m.last[i])*.25)
                               - distance*(3-m.motivation/100) + (m.goal==i ? 60 : 0);
                if(score <= best) continue;
                best = score;
                target = i;
                task = z.alert ? "Inspeccionar" : z.dry ? "Regar" : z.growth>=100 ? "Cosechar" : "Revisar";
                reason = z.urgent ? "Alerta urgente" : z.alert ? "Alerta de plaga" : z.dry ? "Suelo seco" :
                         z.growth>=100 ? "Cultivo maduro" : fresh ? "Cultivo nuevo" : t<480 ? "Inspección matinal" : t>=1020 ? "Última ronda" : "Ronda de vigilancia";
            }
            if(target != m.goal || !task.equals(m.task) || (target>=0 && m.revision!=p.plots[target].version)) m.progress = 0;
            m.goal = m.focus = target;
            m.task = task;
            m.reason = reason;
            if(target < 0){ m.action = "En espera"; return; }
            Plot z = p.plots[target]; m.revision = z.version;
            if(walk(m,z.x,z.y)){
                m.action = "Caminando";
                return;
            }
            m.action = task.equals("Regar") ? "Regando" : task.equals("Inspeccionar") ?
                       "Inspeccionando" : task.equals("Cosechar") ? "Cosechando" : "Revisando";
            if(++m.progress >= 10){
                m.effect = z.alert ? "inspect" : z.dry ? "water" : z.growth>=100 ? "harvest" : "visit";
                m.last[target]=p.tick;
                m.seen[target]=z.version;
                m.visits++;
                if(m.seen[target]>0) m.knowledge=(int)Arrays.stream(m.seen).filter(v->v>0).count();
                m.progress=0;
                m.goal=-1;
            }
        }
        void decide(Mind m, Perception p){
            plan(m,p);
            m.fatigue=100-m.energy;
            m.motivation=Math.max(0,100-.55*m.fatigue-.35*m.hunger);
        }
    }

    static class Farmer extends AgentBESA {
        Farmer(Mind m, StructBESA s) throws Exception {
            super("Campesino"+m.id,m,s,.91);
        }
        public void setupAgent() {}
        public void shutdownAgent() {}
    }

    static final Map<Integer,Farmer> agents = new HashMap<>();
    static void step(World w) throws Exception {
        Set<Integer> active=new HashSet<>();
        for(Mind m:w.farmers) active.add(m.id);
        for(int id:new ArrayList<>(agents.keySet())){
            if(!active.contains(id)){
                AdmBESA.getInstance().killAgent(agents.remove(id).getAid(),.91);
            }
        }
        Perception p=new Perception();
        p.tick=w.tick;
        p.minute=w.minute;
        p.plots=w.plots;
        p.reserved=new boolean[w.plots.length];
        for(int i=0;i<w.farmers.length;i++){
            Mind m=w.farmers[i];
            if(!agents.containsKey(m.id)){
                if(m.last==null){
                    m.last=new long[w.plots.length];
                    m.seen=new int[w.plots.length];
                }
                StructBESA s=new StructBESA();
                s.addBehavior("Cuidado");
                s.bindGuard("Cuidado",React.class);
                Farmer farmer=new Farmer(m,s);
                farmer.start();
                agents.put(m.id,farmer);
            }
            agents.get(m.id).sendEvent(new EventBESA(React.class.getName(),p));
            Mind r=replies.poll(3,TimeUnit.SECONDS);
            if(r==null || r.id!=m.id) throw new IllegalStateException("Sin respuesta BESA");
            if(r.focus>=0) p.reserved[r.focus]=true;
            w.farmers[i]=r;
        }
        System.out.println("LIVE "+json.toJson(w.farmers));
    }
    public static void main(String[] args){
        try{
            Scanner in=new Scanner(System.in);
            while(in.hasNextLine())step(json.fromJson(in.nextLine(),World.class));
            System.exit(0);
        }catch(Throwable e){e.printStackTrace();System.exit(1);}
    }
}
