import java.util.*;

/** A* sobre celdas de media unidad. Solo se recalcula al cambiar de destino o mapa. */
final class Paths {
    static final int N=249, C=N/2;
    final byte[] cost=new byte[N*N];
    final int[] best=new int[N*N],prev=new int[N*N],stamp=new int[N*N];
    int search;
    static int at(double x,double y){
        return Math.clamp(Math.round(x*2)+C,0,N-1)+N*Math.clamp(Math.round(y*2)+C,0,N-1);
    }
    static double x(int i){return (i%N-C)*.5;}
    static double y(int i){return (i/N-C)*.5;}
    Paths(double[][] walls){
        for(int i=0;i<cost.length;i++){
            double a=Math.abs(x(i)),b=Math.abs(y(i));
            boolean road=Math.max(a,b)>28 ? Math.min(Math.abs(Math.IEEEremainder(a,5.6)),Math.abs(Math.IEEEremainder(b,5.6)))<.45 :
                a<.6 || Math.abs(a-22)<.6 || Math.abs(a-9.5)<.45 || b<.5 || Math.abs(b-6.5)<.5 || Math.abs(b-3.5)<.5 || Math.abs(b-14.5)<.5 || Math.abs(b-17.5)<.5 || Math.abs(b-20.5)<.5;
            cost[i]=(byte)(a>57||b>57?0:road?10:15);
        }
        for(double[] r:walls){
            int lo=at(r[0]-r[2],r[1]-r[3]),hi=at(r[0]+r[2],r[1]+r[3]);
            for(int j=lo/N;j<=hi/N;j++)for(int k=lo%N;k<=hi%N;k++){
                if(r.length>4){
                    if(j>lo/N&&j<hi/N&&k>lo%N&&k<hi%N)continue;
                    if(j==lo/N&&k==at(r[0],r[1])%N)continue;
                }
                cost[j*N+k]=0;
            }
        }
    }
    int open(int cell){
        if(cost[cell]>0)return cell;
        for(int radius=1;radius<15;radius++)
            for(int j=-radius;j<=radius;j++)for(int i=-radius;i<=radius;i++){
                int n=cell+i+N*j;
                if(n>=0&&n<cost.length&&cost[n]!=0)return n;
            }
        return cell;
    }
    record Node(int cell,int g,int score) implements Comparable<Node>{
        public int compareTo(Node other){int d=score-other.score;return d!=0?d:cell-other.cell;}
    }
    int[] path(int start,int end){
        if(start==end)return new int[0];
        int id=++search;
        PriorityQueue<Node> q=new PriorityQueue<>();
        q.add(new Node(start,0,0));
        stamp[start]=id;best[start]=0;
        while(!q.isEmpty()){
            Node u=q.poll();int a=u.cell;
            if(u.g!=best[a])continue;
            if(a==end){
                int size=0;
                for(int k=end;k!=start;k=prev[k])size++;
                int[] result=new int[size];
                for(int k=end;k!=start;k=prev[k])result[--size]=k;
                return result;
            }
            for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
                int b=a+dx+N*dy;
                if(cost[b]==0||cost[a+dx]==0||cost[a+N*dy]==0)continue;
                if(bypass>=0&&(occupied(b)||occupied(a+dx)||occupied(a+N*dy)))continue;
                int g=u.g+cost[b]*(dx*dy==0?10:14)*(feared(b)?4:1);
                if(stamp[b]==id&&best[b]<=g)continue;
                best[b]=g;prev[b]=a;stamp[b]=id;
                int ax=Math.abs(b%N-end%N),ay=Math.abs(b/N-end/N);
                q.add(new Node(b,g,g+100*Math.max(ax,ay)+40*Math.min(ax,ay)));
            }
        }
        return null;
    }
    // Reservas exclusivas. Conservamos también el origen hasta el siguiente minuto:
    // nadie intercambia posiciones ni atraviesa una diagonal ocupada.
    final String[] owner=new String[N*N];
    boolean traffic;
    int bypass=-1;
    void begin(Live.World w){
        traffic=w.avoidance;
        if(!traffic){
            if(w.residents!=null)for(Live.Resident r:w.residents)r.mapX=r.mapY=null;
            return;
        }
        Arrays.fill(owner,null);
        if(w.vehicles!=null)for(double[] v:w.vehicles){
            for(double dx=-v[2];dx<=v[2];dx+=.4)
                for(double dy=-v[3];dy<=v[3];dy+=.4)
                    owner[at(v[0]+dx,v[1]+dy)]="Vehículo";
        }
        for(Live.Mind input:w.farmers){
            Live.Mind m=Live.agents.get(input.uid).mind;
            m.placed=false;
            if(input.absent||m.indoors)continue;
            int a=at(m.x,m.y);
            if(cost[a]>0 && owner[a]==null)place(m,a);
        }
        if(w.residents!=null)for(Live.Resident r:w.residents){
            Live.Mind m=Live.agents.get(r.uid).mind;
            if(r.bus)continue;
            if("Durmiendo".equals(r.action)||"En la escuela".equals(r.action)){
                m.route=null;r.mapX=r.mapY=null;m.waiting=0;continue;
            }
            int i=r.patio;
            double px=r.homeX+(i%3-1)*.5;
            double py=r.homeY-1.25-(i/3)*.5;
            if(!r.circuit){r.aimX=px;r.aimY=py;}
            int cell=r.leavingSchool?at(17,8.5):r.mapX==null||r.mapY==null?at(px,py):at(r.mapX,r.mapY);
            int a=vacancy(cell);
            if(m.x!=x(a)||m.y!=y(a))m.route=null;
            place(m,a);
        }
        if(w.residents!=null)for(Live.Resident r:w.residents){
            if(r.bus)continue;
            if("Durmiendo".equals(r.action)||"En la escuela".equals(r.action))continue;
            Live.Mind m=Live.agents.get(r.uid).mind;
            m.focus=-1;m.stranded=false;m.passage=m.yieldTo=null;
            double ox=m.x,oy=m.y;
            int pace=r.pace!=0?r.pace:r.age>=60?3:2;
            if(r.age>=2 && (w.tick+r.uid.hashCode())%pace==0){
                move(m,r.aimX,r.aimY);
                finish(m);
            }
            boolean moved=m.x!=ox||m.y!=oy;
            r.gait=moved?(pace==1?"Corriendo":pace==3?"Paseando":"Caminando"):"En pausa";
            if(moved)r.energy=Math.max(0,r.energy-(pace==1?.035:.012));
            r.mapX=m.x;r.mapY=m.y;
            r.passage=m.passage;r.yieldTo=m.yieldTo;r.waiting=m.waiting;
        }
    }
    int vacancy(int origin){
        if(cost[origin]>0 && owner[origin]==null)return origin;
        int best=-1;
        for(int r=1;r<=18;r++){
            int score=Integer.MAX_VALUE;
            for(int j=-r;j<=r;j++)for(int i=-r;i<=r;i++){
                if(Math.max(Math.abs(j),Math.abs(i))!=r)continue;
                int cell=origin+j*N+i;
                if(cell<0||cell>=cost.length||cost[cell]==0||owner[cell]!=null)continue;
                int s=i*i+j*j;
                if(s<score){score=s;best=cell;}
            }
            if(best!=-1)return best;
        }
        throw new IllegalStateException("Sin espacio peatonal en "+origin);
    }
    void place(Live.Mind m,int cell){
        owner[cell]=m.uid;
        m.placed=true;
        m.x=x(cell);m.y=y(cell);
    }
    void finish(Live.Mind m){
        if(!traffic)return;
        if(!m.placed&&!m.indoors){
            place(m,vacancy(at(m.x,m.y)));
            m.route=null;
        }
        if(!"espera".equals(m.passage))m.waiting=0;
    }
    boolean occupied(int cell){
        return bypass>=0 && owner[cell]!=null && cell!=bypass &&
            Math.abs(cell%N-bypass%N)<=3 && Math.abs(cell/N-bypass/N)<=3;
    }
    String conflict(int a,int b){
        if(owner[b]!=null)return owner[b];
        if(a%N!=b%N&&a/N!=b/N){
            int c=a/N*N+b%N,d=b/N*N+a%N;
            return owner[c]!=null?owner[c]:owner[d];
        }
        return null;
    }
    // C5: lugares de accidentes recordados por quien planifica (x, y, radio). Se evitan si hay alternativa.
    double[] danger;
    boolean feared(int cell){
        if(danger==null)return false;
        double cx=x(cell),cy=y(cell);
        for(int i=0;i+2<danger.length;i+=3)
            if(Math.hypot(cx-danger[i],cy-danger[i+1])<=danger[i+2])return true;
        return false;
    }
    static class Route { Paths graph; int end,step; int[] nodes; }
    Route plan(int start,int end){
        Route r=new Route();r.graph=this;r.end=end;r.nodes=path(start,end);
        return r;
    }
    boolean move(Live.Mind m,double tx,double ty){
        int start=open(at(m.x,m.y)),end=open(at(tx,ty));
        if(traffic&&!m.placed){
            // Alguien ya dentro puede seguir en casa sin usar una plaza de la calle.
            if(start==end){m.route=null;return false;}
            start=vacancy(start);
            place(m,start);m.route=null;
        }
        Route r=m.route;
        if(r==null||r.graph!=this||r.end!=end){
            danger=m.avoid;
            try{m.route=r=plan(start,end);}finally{danger=null;}
        }
        if(r.nodes==null){m.stranded=true;return true;}
        if(r.step==r.nodes.length){
            m.x=x(end);m.y=y(end);
            return false;
        }
        int next=r.nodes[r.step];
        if(traffic){
            String other=conflict(start,next);
            if(other!=null){
                m.yieldTo=other;
                // En un servicio compartido se puede ocupar un puesto contiguo
                // por la misma ruta transitable. No adelantar labores de parcela.
                if(m.focus<0 && owner[end]!=null && r.nodes.length-r.step<=2){
                    m.passage="puesto";
                    return false;
                }
                Route detour;
                bypass=start;
                try{detour=plan(start,end);}finally{bypass=-1;}
                if(detour.nodes==null&&m.focus<0){
                    // Acceso ocupado: buscar una plaza vecina conectada, sin cruzar muros.
                    int best=Integer.MAX_VALUE;
                    for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
                        int b=end+i+N*j;
                        if(cost[b]==0||cost[end+i]==0||cost[end+j*N]==0||owner[b]!=null)continue;
                        Route alternative;
                        bypass=start;
                        try{alternative=plan(start,b);}finally{bypass=-1;}
                        if(alternative.nodes!=null && alternative.nodes.length<best){
                            best=alternative.nodes.length;detour=alternative;
                        }
                    }
                }
                if(detour.nodes==null||detour.nodes.length==0){
                    m.waiting++;
                    // Deshacer el encuentro de frente en un paso estrecho.
                    if(m.waiting>=3&&(m.id+m.waiting)%2==0){
                        for(int off:new int[]{1,N,-1,-N}){
                            int b=start+off;
                            if(cost[b]==0||owner[b]!=null)continue;
                            m.route=null;place(m,b);m.passage="cede";return true;
                        }
                    }
                    m.passage="espera";
                    return true;
                }
                m.route=r=detour;next=r.nodes[0];
                m.passage="desvío";
            }
            place(m,next);
        }else{m.x=x(next);m.y=y(next);}
        r.step++;
        return true;
    }
}
