using UnityEngine;

namespace Lessons.M6.Y3
{
    public class Spawner : MonoBehaviour
    {
        public GameObject[] prefabs;
        public float spawnInterval = 1.2f;
        public float rangeX = 2f;

        // Вызывается один раз при старте сцены
        void Start()
        {
            // Расписание: Unity сама вызывает Spawn каждые spawnInterval секунд
            InvokeRepeating(nameof(Spawn), spawnInterval, spawnInterval);
        }

        // Создаёт случайный префаб в случайном месте над экраном
        private void Spawn()
        {
            int index = Random.Range(0, prefabs.Length);
            float x = Random.Range(-rangeX, rangeX);
            Vector3 position = new Vector3(x, transform.position.y, 0f);

            Instantiate(prefabs[index], position, Quaternion.identity);
        }
    }
}
