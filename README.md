# Simple SMA Demo

In this demo we show how you can use the Sustainability Measurment Agent [SMA](https://github.com/ISE-TU-Berlin/sustainability-measurement-agent) to measure energy consumption in complex deployments.

⚠️ This is a demo, in a real experiment, you need to make sure the enviroment you measure supports Kepler or other energy measurement tools. You can use for example the [SMA Deployment](https://github.com/tawalaya/sustainability-measurement-enviroment) as a startingpoint with Hetzner Cloud (~€3,67 per day).

## Senario
In this demo, we run [Camunda](https://camunda.com/) on a Kind cluster and deploy a simple Service Task Worker. That has two implementations, one that is doing nothing and one that hit the CPU. When the worker is deployed it will deploy a very simple process with a time-trigger that will execute the service task 30 seconds. 

<img src="docs/process.png" alt="Process" width="250" />

We use the `test_driver.py` to observe the task worker and modify the implementation of the service task. The SMA will measure the energy consumption of the worker pod and we can see how much energy is consumed by the two implementations. 

## Prerequisites
- [Docker](https://docs.docker.com/get-docker/)
- [Kind](https://kind.sigs.k8s.io/)
- [Pipenv](https://pipenv.pypa.io/en/latest/)


## Setup
![Overview](docs/cluster-diagram.svg)

1. Clone the repository.
2. Navigate to the project directory and install dependencies using pipenv:
   ```bash
   pipenv install
   ```
3. Start the Kind cluster:
   ```bash
   ./kind-setup.sh
   ```

4. Verify that its working by going to [Camunda Operate](http://localhost:8080). User and password is `demo`.
5. Deploy a Service Task Worker to the Cluster:
```bash
cd worker
./deploy.sh
```
6. Run the SMA expiment:
```bash
pipenv run python test_driver.py
``` 
7. Review the data, open the review.ipynb notebook and run all cells. You should see the energy consumption of the worker pod for two differnt implementations of the service task.

## Cleanup
To clean up the cluster, run the following command:
```bash
./cleanup.sh
```
It will delete the cluster and all resources created in it.