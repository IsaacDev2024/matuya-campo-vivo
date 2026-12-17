import BESA.Kernel.Agent.*;
import BESA.Kernel.Agent.Event.*;
import com.google.gson.Gson;
import java.util.*;
import java.util.concurrent.*;

public class Campo {
    static class Memory extends StateBESA {
        Set<Integer> visited = new HashSet<>();
    }
    static class Survey extends DataBESA {
        int id, turn;
        double[] score;
        int[] reported;
    }
    static final BlockingQueue<Integer> results = new LinkedBlockingQueue<>();

    public static class Choose extends GuardBESA {
        public void funcExecGuard(EventBESA event) {
            Survey s = (Survey)event.getData();
            Memory m = (Memory)getAgent().getState();
            if (s.turn == 0) m.visited.clear();
            for (int j : s.reported) m.visited.add(j);
            int choice = -1;
            for (int j=0; j<s.score.length; j++) {
                if (!m.visited.contains(j) && (choice<0 || s.score[j]>s.score[choice])) choice=j;
            }
            m.visited.add(choice);
            results.add(choice);
        }
    }
    static class Farmer extends AgentBESA {
        Farmer(int i, StructBESA structure) throws Exception {
            super("Familia"+i,new Memory(),structure,0.91);
        }
        public void setupAgent() {}
        public void shutdownAgent() {}
    }
    static void work() throws Exception {
        Farmer[] farmers = new Farmer[2];
        for(int i=0;i<2;i++){
            StructBESA structure = new StructBESA();
            structure.addBehavior("Recorrido");
            structure.bindGuard("Recorrido", Choose.class);
            farmers[i]=new Farmer(i,structure);
            // BESA espera con wait() sobre el agente. Evitar un signal() previo a la espera.
                synchronized (farmers[i]) { farmers[i].start(); }
        }
        Gson gson = new Gson();
        Scanner input = new Scanner(System.in);
        while(input.hasNextLine()){
            Survey s = gson.fromJson(input.nextLine(),Survey.class);
            farmers[s.id].sendEvent(new EventBESA(Choose.class.getName(),s));
            Integer response = results.poll(4,TimeUnit.SECONDS);
            if(response==null) throw new TimeoutException("BESA");
            System.out.println("ZONE "+response);
        }
    }
    public static void main(String[] args) {
        try {work(); System.exit(0);}
        catch(Throwable e){e.printStackTrace(); System.exit(1);}
    }
}
