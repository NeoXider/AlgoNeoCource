using UnityEngine;

namespace Lessons.M5.Y2
{
    public class EnemySpawner : MonoBehaviour
    {
        public EnemyUnit enemyPrefab;
        public float spawnInterval = 1.5f;
        public float rangeX = 2.2f;

        private float timer;

        // Вызывается каждый кадр
        void Update()
        {
            timer += Time.deltaTime;

            // Время следующего врага ещё не пришло
            if (timer < spawnInterval)
            {
                return;
            }

            timer = 0f;
            SpawnEnemy();
        }

        // Создаёт врага в случайном месте над экраном
        private void SpawnEnemy()
        {
            float x = Random.Range(-rangeX, rangeX);
            Vector3 position = new Vector3(x, transform.position.y, 0f);

            Instantiate(enemyPrefab, position, Quaternion.identity);
        }
    }
}
